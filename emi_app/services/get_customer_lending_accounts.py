import requests
from django.db.models import F
from ..models import LoanRepaymentSummary, LoanEmiSchedule

ACCOUNT_SERVICE_URL = "http://127.0.0.1:8004/account/account/account-details/"
BASE_PRODUCTS_URL = "http://localhost:8002/addproductapi/list/base-products/"

LENDING_PRODUCT_GROUPS = ["PGR9151"]

#helper function to extract interest rate from product parameters
def extract_interest_rate(product):

    parameters = product.get("parameters", [])

    for param in parameters:
        if param.get("parameter_code") == "INTEREST_RATE":
            return float(param.get("value", 0))

    return 0


def get_customer_lending_accounts(customer_id):

    # 🔹 1. Fetch accounts
    acc_res = requests.get(f"{ACCOUNT_SERVICE_URL}{customer_id}/")

    if acc_res.status_code != 200:
        raise Exception("Account service failed")

    acc_data = acc_res.json()

    accounts = acc_data.get("accounts", [])

    # 🔹 2. Filter lending accounts
    loan_accounts = []
    for acc in accounts:
        if str(acc.get("product_group_id", "")).upper() in LENDING_PRODUCT_GROUPS:
            loan_accounts.append(acc)

    loan_ids = [acc["account_number"] for acc in loan_accounts]

    # 🔹 3. Fetch summaries
    summaries = LoanRepaymentSummary.objects.filter(
        loan_account_id__in=loan_ids
    )

    summary_map = {s.loan_account_id: s for s in summaries}

    # 🔹 4. Fetch next EMI
    emis = LoanEmiSchedule.objects.filter(
        loan_account_id__in=loan_ids,
        is_active=True,
        paid_amount__lt=F("total_due")
    ).order_by("emi_number")

    next_emi_map = {}
    for emi in emis:
        if emi.loan_account_id not in next_emi_map:
            next_emi_map[emi.loan_account_id] = emi

    # 🔹 5. Fetch product details
    product_map = {}

    for acc in loan_accounts:
        product_id = acc.get("product_id")

        if product_id and product_id not in product_map:
            try:
                res = requests.get(f"{BASE_PRODUCTS_URL}{product_id}/")
                if res.status_code == 200:
                    product_map[product_id] = res.json()
            except Exception:
                product_map[product_id] = {}

    # 🔹 6. Build response
    loans = []

    for acc in loan_accounts:

        loan_id = acc["account_number"]
        summary = summary_map.get(loan_id)

        if not summary:
            continue

        product = product_map.get(acc.get("product_id"), {})
        next_emi = next_emi_map.get(loan_id)

        total_loan = float(summary.total_loan_amount)
        total_amount_paid = float(summary.total_amount_paid)

        progress = (total_amount_paid / total_loan * 100) if total_loan else 0

        interest_rate = extract_interest_rate(product)

        loans.append({
            "loan_account_id": loan_id,
            "product_name": product.get("product_name"),
            "interest_rate": f"{interest_rate}%",  # ✅ FIX

            "principal": total_loan,
            "emi_amount": float(next_emi.emi_amount) if next_emi else 0,
            "next_due_date": next_emi.due_date if next_emi else None,

            "total_amount_paid": total_amount_paid,
            "total_loan_amount": total_loan,
            "progress_percentage": round(progress, 2),

            "status": acc.get("status")
        })
        

    return {
        "customer_id": customer_id,
        "total_loans": len(loans),
        "loans": loans
    }