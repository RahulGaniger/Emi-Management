from django.db import transaction
from django.utils import timezone
from ..models import LoanForeclosure
from ..kafka.event.foreclosure_event import publish_foreclosure_event

# adjust imports
from ..models import LoanEmiSchedule, LoanRepaymentSummary


class LoanForeclosurePaymentService:

    @staticmethod
    @transaction.atomic
    def process_payment(loan_account_id, payment_reference=None):
        try:
            foreclosure = LoanForeclosure.objects.get(loan_account_id=loan_account_id)
        except LoanForeclosure.DoesNotExist:
            return {
                "success": False,
                "message": "Foreclosure not found"
            }

        # 🔴 Validation
        if foreclosure.status != "APPROVED":
            return {
                "success": False,
                "message": "Foreclosure must be approved"
            }

        if foreclosure.status == "COMPLETED":
            return {
                "success": False,
                "message": "Already completed"
            }

        loan_account_id = foreclosure.loan_account_id

        # ✅ STEP 1: Update EMI Schedule (LOCAL)
        LoanEmiSchedule.objects.filter(
            loan_account_id=loan_account_id,
            status__in=["UPCOMING", "OVERDUE"]
        ).update(
            status="PAID",
            paid_date=timezone.now()
        )

        # Optional: deactivate all
        LoanEmiSchedule.objects.filter(
            loan_account_id=loan_account_id
        ).update(is_active=False)

        # ✅ STEP 2: Update Repayment Summary (LOCAL)
        # inside your foreclosure service

        try:
            summary = LoanRepaymentSummary.objects.get(
                loan_account_id=loan_account_id
            )

            # 🔹 Add remaining amounts into paid
            remaining_principal = summary.outstanding_principal
            remaining_total = summary.outstanding_amount

            summary.total_principal_paid += remaining_principal
            summary.total_amount_paid += remaining_total

            # (optional: split interest if you track it separately)

            # 🔹 Zero out outstanding
            summary.outstanding_principal = 0
            summary.outstanding_amount = 0

            # 🔹 Status update
            summary.status = "FORECLOSED"

            # 🔹 No more dues
            summary.next_due_date = None

            # 🔹 Payment tracking
            summary.last_payment_date = timezone.now()

            summary.save()

        except LoanRepaymentSummary.DoesNotExist:
            pass

        # ✅ STEP 3: Mark Foreclosure COMPLETED
        foreclosure.status = "COMPLETED"
        foreclosure.is_active = False
        foreclosure.save()

        # ✅ STEP 4: Publish Kafka Event (REMOTE SERVICE)
        publish_foreclosure_event(
            foreclosure=foreclosure,
            payment_reference=payment_reference
        )

        return {
            "success": True,
            "message": "Foreclosure completed successfully"
        }