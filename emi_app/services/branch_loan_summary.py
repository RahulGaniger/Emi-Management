import requests

ACCOUNT_SERVICE_URL = "http://127.0.0.1:8004/account/accounts/branch/"
EMI_SERVICE_URL = "http://127.0.0.1:8020/emi/api/emi/summary/"

LENDING_PRODUCT_GROUPS = ['PGR9151']


def get_branch_loan_summary(branch_id):

    # 🔹 1. Fetch accounts by branch
    acc_res = requests.get(f"{ACCOUNT_SERVICE_URL}{branch_id}/")

    if acc_res.status_code != 200:
        raise Exception("Account service failed")

    acc_data = acc_res.json()

    # 🔥 flatten grouped accounts
    grouped_accounts = acc_data.get("accounts_grouped_by_status", {})

    accounts = []
    for _, acc_list in grouped_accounts.items():
        accounts.extend(acc_list)

    print("ALL ACCOUNTS:", accounts)

    # 🔹 filter loans
    loan_accounts = [
        acc for acc in accounts
        if str(acc.get("product_group_id")).upper() in LENDING_PRODUCT_GROUPS
    ]

    print("FILTERED LOANS:", loan_accounts)
    total_loans = len(loan_accounts)
    total_loan_amount = 0
    total_paid = 0
    total_outstanding = 0

    loan_details = []

    # 🔹 3. Fetch EMI summary for each loan
    for acc in loan_accounts:

        loan_account_id = acc["account_number"]

        try:
            emi_res = requests.get(
                f"{EMI_SERVICE_URL}{loan_account_id}/",
                timeout=3
            )

            if emi_res.status_code != 200:
                continue

            emi_data = emi_res.json()

            loan_amount = emi_data.get("total_loan_amount", 0)
            paid = emi_data.get("total_paid", 0)
            outstanding = emi_data.get("outstanding_amount", 0)

            total_loan_amount += loan_amount
            total_paid += paid
            total_outstanding += outstanding

            loan_details.append({
                "loan_account_id": loan_account_id,
                "customer_id": acc.get("customer_id"),
                "loan_amount": loan_amount,
                "total_paid": paid,
                "outstanding": outstanding,
                "status": acc.get("status")
            })

        except Exception:
            continue

    return {
        "branch_id": branch_id,
        "total_loans": total_loans,
        "total_loan_amount": total_loan_amount,
        "total_paid": total_paid,
        "total_outstanding": total_outstanding,
        "loans": loan_details
    }