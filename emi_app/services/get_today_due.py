from datetime import date
from ..models import LoanEmiSchedule


def get_today_due(loan_account_id):

    today = date.today()

    # Get all EMIs due till today and not fully paid
    emis = LoanEmiSchedule.objects.filter(
        loan_account_id=loan_account_id,
        due_date__lte=today,
        is_active=True
    ).order_by("emi_number")

    total_due = 0
    breakdown = []

    for emi in emis:

        remaining = emi.total_due - emi.paid_amount

        if remaining > 0:
            total_due += remaining

            breakdown.append({
                "emi_id": emi.id,
                "emi_number": emi.emi_number,
                "due_date": emi.due_date,
                "remaining_amount": remaining,
                "status": emi.status
            })

    return {
        "loan_account_id": loan_account_id,
        "total_due_today": total_due,
        "emis": breakdown
    }