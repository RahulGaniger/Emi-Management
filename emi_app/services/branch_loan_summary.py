# import requests

# ACCOUNT_SERVICE_URL = "http://127.0.0.1:8004/account/accounts/branch/"
# EMI_SERVICE_URL = "http://127.0.0.1:8020/emi/api/emi/summary/"

# LENDING_PRODUCT_GROUPS = ['PGR9151']


# def get_branch_loan_summary(branch_id):

#     # 🔹 1. Fetch accounts by branch
#     acc_res = requests.get(f"{ACCOUNT_SERVICE_URL}{branch_id}/")

#     if acc_res.status_code != 200:
#         raise Exception("Account service failed")

#     acc_data = acc_res.json()

#     # 🔥 flatten grouped accounts
#     grouped_accounts = acc_data.get("accounts_grouped_by_status", {})

#     accounts = []
#     for _, acc_list in grouped_accounts.items():
#         accounts.extend(acc_list)

#     print("ALL ACCOUNTS:", accounts)

#     # 🔹 filter loans
#     loan_accounts = [
#         acc for acc in accounts
#         if str(acc.get("product_group_id")).upper() in LENDING_PRODUCT_GROUPS
#     ]

#     print("FILTERED LOANS:", loan_accounts)
#     total_loans = len(loan_accounts)
#     total_loan_amount = 0
#     total_amount_paid = 0
#     total_outstanding = 0

#     loan_details = []

#     # 🔹 3. Fetch EMI summary for each loan
#     for acc in loan_accounts:

#         loan_account_id = acc["account_number"]

#         try:
#             emi_res = requests.get(
#                 f"{EMI_SERVICE_URL}{loan_account_id}/",
#                 timeout=3
#             )

#             if emi_res.status_code != 200:
#                 continue

#             emi_data = emi_res.json()

#             loan_amount = emi_data.get("total_loan_amount", 0)
#             paid = emi_data.get("total_amount_paid", 0)
#             outstanding = emi_data.get("outstanding_amount", 0)

#             total_loan_amount += loan_amount
#             total_amount_paid += paid
#             total_outstanding += outstanding

#             loan_details.append({
#                 "loan_account_id": loan_account_id,
#                 "customer_id": acc.get("customer_id"),
#                 "loan_amount": loan_amount,
#                 "total_amount_paid": paid,
#                 "outstanding": outstanding,
#                 "status": acc.get("status")
#             })

#         except Exception:
#             continue

#     return {
#         "branch_id": branch_id,
#         "total_loans": total_loans,
#         "total_loan_amount": total_loan_amount,
#         "total_amount_paid": total_amount_paid,
#         "total_outstanding": total_outstanding,
#         "loans": loan_details
#     }


import requests
from datetime import date, timedelta
from django.db.models import Sum, F
from django.utils.timezone import now

from ..models import LoanRepaymentSummary, LoanEmiSchedule, LoanEmiPayment


ACCOUNT_SERVICE_URL = "http://127.0.0.1:8004/account/accounts/branch/"

LENDING_PRODUCT_GROUPS = ["PGR9151"]


def get_branch_loan_summary(branch_id):

    today = now().date()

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

    # 🔹 2. Filter loan accounts
    loan_accounts = [
        acc for acc in accounts
        if str(acc.get("product_group_id")).upper() in LENDING_PRODUCT_GROUPS
    ]

    loan_account_ids = [acc["account_number"] for acc in loan_accounts]

    # 🔥 3. FETCH ALL DATA IN BULK (NO LOOP API CALLS)

    summaries = LoanRepaymentSummary.objects.filter(
        loan_account_id__in=loan_account_ids
    )

    schedules = LoanEmiSchedule.objects.filter(
        loan_account_id__in=loan_account_ids,
        is_active=True
    )

    payments = LoanEmiPayment.objects.filter(
        loan_account_id__in=loan_account_ids
    )

    # 🔹 Portfolio totals
    total_loans = len(loan_account_ids)

    total_loan_amount = summaries.aggregate(
        total=Sum("total_loan_amount")
    )["total"] or 0

    total_amount_paid = summaries.aggregate(
        total=Sum("total_amount_paid")
    )["total"] or 0

    total_outstanding = summaries.aggregate(
        total=Sum("outstanding_amount")
    )["total"] or 0

    # 🔹 Collections
    today_collection = payments.filter(
        payment_date__date=today
    ).aggregate(total=Sum("amount_paid"))["total"] or 0

    month_collection = payments.filter(
        payment_date__month=today.month,
        payment_date__year=today.year
    ).aggregate(total=Sum("amount_paid"))["total"] or 0

    # 🔹 DUES
    due_today_qs = schedules.filter(
        due_date=today,
        paid_amount__lt=F("total_due")
    )

    overdue_qs = schedules.filter(
        due_date__lt=today,
        paid_amount__lt=F("total_due")
    )

    upcoming_qs = schedules.filter(
        due_date__gt=today,
        due_date__lte=today + timedelta(days=7)
    )

    total_due_today = sum(e.total_due - e.paid_amount for e in due_today_qs)
    overdue_amount = sum(e.total_due - e.paid_amount for e in overdue_qs)
    upcoming_due = sum(e.total_due for e in upcoming_qs)

    # 🔹 RISK
    high_risk = overdue_qs.filter(
        due_date__lt=today - timedelta(days=30)
    ).count()

    medium_risk = overdue_qs.count() - high_risk
    low_risk = total_loans - overdue_qs.count()

    # 🔹 STATUS DISTRIBUTION
    active = len([acc for acc in loan_accounts if acc.get("status") == "Active"])
    pending = len([acc for acc in loan_accounts if acc.get("status") == "Pending"])
    closed = len([acc for acc in loan_accounts if acc.get("status") == "Closed"])

    # 🔹 PERFORMANCE
    collection_efficiency = (
        (total_amount_paid / total_loan_amount) * 100
        if total_loan_amount else 0
    )

    # 🔹 TOP DEFAULTERS
    top_defaulters = []

    for emi in overdue_qs.order_by("due_date")[:5]:
        top_defaulters.append({
            "loan_account_id": emi.loan_account_id,
            "overdue_amount": float(emi.total_due - emi.paid_amount),
            "due_date": emi.due_date
        })

    # 🔹 LOAN DETAILS (MAP WITH SUMMARY)
    summary_map = {
        s.loan_account_id: s for s in summaries
    }

    loan_details = []

    for acc in loan_accounts:
        loan_id = acc["account_number"]
        summary = summary_map.get(loan_id)

        if not summary:
            continue

        loan_details.append({
            "loan_account_id": loan_id,
            "customer_id": acc.get("customer_id"),
            "loan_amount": float(summary.total_loan_amount),
            "total_amount_paid": float(summary.total_amount_paid),
            "outstanding": float(summary.outstanding_amount),
            "status": acc.get("status")
        })

    # 🔥 FINAL RESPONSE
    return {
        "branch_id": branch_id,

        "portfolio": {
            "total_loans": total_loans,
            "total_loan_amount": float(total_loan_amount),
            "total_amount_paid": float(total_amount_paid),
            "total_outstanding": float(total_outstanding)
        },

        "collections": {
            "today_collection": float(today_collection),
            "this_month_collection": float(month_collection)
        },

        "dues": {
            "total_due_today": float(total_due_today),
            "overdue_amount": float(overdue_amount),
            "upcoming_due": float(upcoming_due)
        },

        "loan_status_distribution": {
            "active": active,
            "pending": pending,
            "closed": closed
        },

        "risk_distribution": {
            "low_risk": low_risk,
            "medium_risk": medium_risk,
            "high_risk": high_risk
        },

        "performance": {
            "collection_efficiency": round(collection_efficiency, 2)
        },

        "top_defaulters": top_defaulters,

        "loans": loan_details
    }