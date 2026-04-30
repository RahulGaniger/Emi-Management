from decimal import Decimal
from django.db import transaction
from django.utils import timezone
from ..models import LoanEmiPayment, LoanEmiSchedule, LoanRepaymentSummary

@transaction.atomic
def make_payment(data):

    loan_account_id = data["loan_account_id"]
    emi_number = data["emi_number"]
    amount = Decimal(str(data["amount_paid"]))
    print(f"Processing payment for Loan Account: {loan_account_id}, EMI: {emi_number}, Amount: {amount}")

    # 🔥 Get correct EMI (IMPORTANT FIX)
    schedule = LoanEmiSchedule.objects.select_for_update().get(
        loan_account_id=loan_account_id,
        emi_number=emi_number,
        is_active=True
    )

    summary = LoanRepaymentSummary.objects.select_for_update().get(
        loan_account_id=loan_account_id
    )

    # 🔥 Validation
    remaining_due = schedule.total_due - schedule.paid_amount

    if remaining_due <= 0:
        raise Exception("EMI already fully paid")

    if amount > remaining_due:
        raise Exception(
            f"Overpayment not allowed for EMI {emi_number}. Remaining due: {remaining_due}"
        )

    # 🔥 Split logic
    interest_due = schedule.interest_amount - schedule.interest_paid
    principal_due = schedule.principal_amount - schedule.principal_paid

    interest_paid = min(amount, interest_due)
    principal_paid = amount - interest_paid

    # update schedule tracking
    schedule.interest_paid += interest_paid
    schedule.principal_paid += principal_paid

    # 🔥 Create payment record
    LoanEmiPayment.objects.create(
        loan_account_id=loan_account_id,
        emi_schedule=schedule,
        amount_paid=amount,
        payment_date=data.get("payment_date", timezone.now()),
        payment_mode=data["payment_mode"],
        reference_id=data["reference_id"],
        principal_paid=principal_paid,
        interest_paid=interest_paid,
        late_fee_paid=schedule.late_fee,
        total_due_paid=amount
    )

    # 🔥 Update EMI schedule
    schedule.paid_amount += amount

    if schedule.paid_amount >= schedule.total_due:
        schedule.actual_payment_date = data.get("payment_date", timezone.now())
        schedule.status = "ON_TIME"
    else:
        schedule.status = "PARTIAL"  # optional (add in model if needed)

    schedule.save()

    # 🔥 Validate against summary outstanding
    if amount > summary.outstanding_amount:
        raise Exception(
            f"Payment exceeds loan outstanding. Remaining: {summary.outstanding_amount}"
        )

    # 🔥 Update summary
    summary.total_amount_paid += amount
    summary.total_principal_paid += principal_paid
    summary.total_interest_paid += interest_paid

    # ✅ Recalculate instead of subtract
    calculated_outstanding = summary.total_loan_amount - summary.total_amount_paid
    summary.outstanding_amount = max(calculated_outstanding, Decimal("0.00"))

    summary.outstanding_principal = max(
    summary.total_loan_amount - summary.total_principal_paid,
    Decimal("0.00")
)
    
    summary.last_payment_date = data.get("payment_date", timezone.now())
    summary.save()

    return {
        "message": "Payment successful",
        "emi_number": emi_number,
        "remaining_due": str(schedule.total_due - schedule.paid_amount)
    }