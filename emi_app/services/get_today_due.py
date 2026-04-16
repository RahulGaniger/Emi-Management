# from datetime import date
# from ..models import LoanEmiSchedule


# def get_today_due(loan_account_id):

#     today = date.today()

#     # Get all EMIs due till today and not fully paid
#     emis = LoanEmiSchedule.objects.filter(
#         loan_account_id=loan_account_id,
#         due_date__lte=today,
#         is_active=True
#     ).order_by("emi_number")

#     total_due = 0
#     breakdown = []

#     for emi in emis:

#         remaining = emi.total_due - emi.paid_amount

#         if remaining > 0:
#             total_due += remaining

#             breakdown.append({
#                 "emi_id": emi.id,
#                 "emi_number": emi.emi_number,
#                 "due_date": emi.due_date,
#                 "remaining_amount": remaining,
#                 "status": emi.status
#             })

#     return {
#         "loan_account_id": loan_account_id,
#         "total_due_today": total_due,
#         "emis": breakdown
#     }


from datetime import date
from ..models import LoanEmiSchedule


def get_today_due(loan_account_id):
    try:
        today = date.today()

        emis = LoanEmiSchedule.objects.filter(
            loan_account_id=loan_account_id,
            due_date__lte=today,
            is_active=True
        ).order_by("emi_number")

        if not emis.exists():
            return {
                "loan_account_id": loan_account_id,
                "total_due_today": 0,
                "emis": [],
                "due_count": 0,
                "is_overdue": False,
                "message": "No EMIs found for this loan account."
            }

        total_due = 0
        breakdown = []
        due_count = 0
        is_overdue = False

        for emi in emis:
            remaining = emi.total_due - emi.paid_amount

            if remaining > 0:
                total_due += remaining
                due_count += 1

                # ✅ Check overdue
                if emi.due_date < today:
                    is_overdue = True

                breakdown.append({
                    "emi_id": emi.id,
                    "emi_number": emi.emi_number,
                    "due_date": emi.due_date,
                    "remaining_amount": remaining,
                    "status": emi.status
                })

        # ✅ No dues case
        if total_due == 0:
            return {
                "loan_account_id": loan_account_id,
                "total_due_today": 0,
                "emis": [],
                "due_count": 0,
                "is_overdue": False,
                "message": "✅ No dues pending as of today. You're all caught up!"
            }

        # ✅ Smart urgency messaging
        if is_overdue:
            message = f"🚨 You have {due_count} overdue EMI(s). Immediate payment recommended."
        elif due_count > 1:
            message = f"⚠️ You have {due_count} EMIs due. Please pay soon to avoid penalties."
        else:
            message = f"⚠️ You have 1 EMI due today."

        return {
            "loan_account_id": loan_account_id,
            "total_due_today": total_due,
            "emis": breakdown,
            "due_count": due_count,
            "is_overdue": is_overdue,
            "message": message
        }

    except Exception as e:
        raise Exception(f"Failed to fetch today's due: {str(e)}")