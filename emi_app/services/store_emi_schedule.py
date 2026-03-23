from django.db import transaction
from ..models import LoanEmiSchedule, LoanRepaymentSummary


@transaction.atomic
def store_emi_schedule(data):

    loan_account_id = data["loan_account_id"]
    repayment_schedule = data["repayment_schedule"]

    total_payment = data.get("total_payment", 0)
    total_interest = data.get("total_interest", 0)

    # ❗ Prevent duplicate schedule creation
    if LoanEmiSchedule.objects.filter(loan_account_id=loan_account_id).exists():
        raise Exception("EMI schedule already exists for this loan")

    schedule_objects = []

    for emi in repayment_schedule:

        schedule_objects.append(
            LoanEmiSchedule(
                loan_account_id=loan_account_id,
                emi_number=emi["period"],
                due_date=emi["due_date"],

                emi_amount=emi["emi"],
                principal_component=emi["principal_paid"],
                interest_component=emi["interest_paid"],

                outstanding_balance=emi["outstanding_balance"],

                total_due=emi["total_due_this_period"],
                carry_forward_due=emi["carry_forward_due_next"],
                late_fee=emi.get("late_fee", 0),

                # 👇 map engine status
                status=emi["payment_status"].upper().replace(" ", "_"),

                # actual payment (if already paid EMI1 etc)
                actual_payment_date=(
                    None if emi["actual_payment_date"] == "Not Paid"
                    else emi["actual_payment_date"]
                ),

                paid_amount=0  # initially no payments recorded
            )
        )

    # 🚀 bulk insert
    LoanEmiSchedule.objects.bulk_create(schedule_objects)

    # ✅ Create summary
    LoanRepaymentSummary.objects.create(
        loan_account_id=loan_account_id,
        total_loan_amount=total_payment,

        total_paid=0,
        total_principal_paid=0,
        total_interest_paid=0,

        outstanding_amount=total_payment,
        outstanding_principal=total_payment,

        next_due_date=repayment_schedule[0]["due_date"] if repayment_schedule else None,
    )