from ..models import LoanEmiPayment, LoanEmiSchedule, LoanRepaymentSummary
from django.db import transaction


@transaction.atomic
def make_payment(data):

    schedule = LoanEmiSchedule.objects.select_for_update().get(
        id=data["emi_id"]
    )

    summary = LoanRepaymentSummary.objects.select_for_update().get(
        loan_account_id=data["loan_account_id"]
    )

    amount = data["amount_paid"]

    # 🔹 Split logic (simple version)
    interest_paid = min(amount, schedule.interest_component)
    principal_paid = amount - interest_paid

    # 🔹 Save payment
    LoanEmiPayment.objects.create(
        loan_account_id=data["loan_account_id"],
        emi_schedule=schedule,
        amount_paid=amount,
        payment_date=data["payment_date"],
        payment_mode=data["payment_mode"],
        reference_id=data["reference_id"],
        principal_paid=principal_paid,
        interest_paid=interest_paid,
        late_fee_paid=schedule.late_fee,
    )

    # 🔹 Update schedule
    schedule.paid_amount += amount

    if schedule.paid_amount >= schedule.total_due:
        schedule.actual_payment_date = data["payment_date"]

    schedule.save()

    # 🔹 Update summary
    summary.total_paid += amount
    summary.total_principal_paid += principal_paid
    summary.total_interest_paid += interest_paid
    summary.outstanding_amount -= amount
    summary.last_payment_date = data["payment_date"]

    summary.save()