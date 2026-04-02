from django.db.models import Sum, F
from datetime import date, timedelta
from ..models import LoanEmiSchedule, LoanRepaymentSummary, LoanEmiPayment


def get_portfolio_overview():

    today = date.today()

    # 🔹 Portfolio Summary
    summary_qs = LoanRepaymentSummary.objects.all()

    total_loans = summary_qs.count()

    #🔹 Disbursed
    total_disbursed = summary_qs.aggregate(
        total=Sum("total_loan_amount")
    )["total"] or 0

    # 🔹 Outstanding
    total_outstanding = summary_qs.aggregate(
        total=Sum("outstanding_amount")
    )["total"] or 0

    # 🔹 Collections
    total_collected = summary_qs.aggregate(
        total=Sum("total_amount_paid")
    )["total"] or 0

    # 🔹 Collections
    today_collection = LoanEmiPayment.objects.filter(
        payment_date__date=today
    ).aggregate(total=Sum("amount_paid"))["total"] or 0

    # 🔹 Dues
    due_today = LoanEmiSchedule.objects.filter(
        due_date=today,
        paid_amount__lt=F("total_due")
    )

    #🔹 Total Due Today
    total_due_today = sum(
        emi.total_due - emi.paid_amount for emi in due_today
    )

    #🔹 Overdue
    overdue = LoanEmiSchedule.objects.filter(
        due_date__lt=today,
        paid_amount__lt=F("total_due")
    )

    overdue_amount = sum(
        emi.total_due - emi.paid_amount for emi in overdue
    )

    # 🔹 Risk
    overdue_counts = overdue.count()

    high_risk = LoanEmiSchedule.objects.filter(
        due_date__lt=today - timedelta(days=30),
        paid_amount__lt=F("total_due")
    ).count()

    medium_risk = overdue_counts - high_risk
    low_risk = total_loans - overdue_counts

    # 🔹 Top Defaulters
    top_defaulters = []

    for emi in overdue.order_by("-due_date")[:5]:
        top_defaulters.append({
            "loan_account_id": emi.loan_account_id,
            "overdue_amount": emi.total_due - emi.paid_amount,
            "due_date": emi.due_date
        })

    return {
        "portfolio_summary": {
            "total_loans": total_loans,
            "total_disbursed": total_disbursed,
            "total_outstanding": total_outstanding,
            "total_collected": total_collected
        },
        "collections": {
            "today_collection": today_collection
        },
        "dues": {
            "total_due_today": total_due_today,
            "overdue_amount": overdue_amount
        },
        "risk": {
            "low_risk": low_risk,
            "medium_risk": medium_risk,
            "high_risk": high_risk
        },
        "top_defaulters": top_defaulters
    }