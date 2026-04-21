from django.db import transaction
from django.utils import timezone
from ..models import LoanForeclosure

# import your loan + EMI models accordingly


class LoanForeclosurePaymentService:

    @staticmethod
    @transaction.atomic
    def process_payment(foreclosure_id, payment_reference=None):
        try:
            foreclosure = LoanForeclosure.objects.get(id=foreclosure_id)
        except LoanForeclosure.DoesNotExist:
            return {"success": False, "message": "Foreclosure not found"}

        # 🔴 Validation
        if foreclosure.status != "APPROVED":
            return {
                "success": False,
                "message": "Foreclosure must be approved before payment"
            }

        loan_account_id = foreclosure.loan_account_id

        # ✅ STEP 1: Mark foreclosure completed
        foreclosure.status = "COMPLETED"
        foreclosure.is_active = False
        foreclosure.save()

        # ✅ STEP 2: Close loan
        from ..models import LoanAccount  

        loan = LoanAccount.objects.get(loan_account_id=loan_account_id)
        loan.status = "CLOSED"
        loan.closed_at = timezone.now()
        loan.save()

        # ✅ STEP 3: Update EMI schedule
        from ..models import LoanEmiSchedule  # adjust import

        LoanEmiSchedule.objects.filter(
            loan_account_id=loan_account_id,
            status="UPCOMING"
        ).update(
            status="PAID",
            paid_date=timezone.now()
        )

        # (Optional) mark all as inactive
        LoanEmiSchedule.objects.filter(
            loan_account_id=loan_account_id
        ).update(is_active=False)

        # ✅ STEP 4: Update repayment summary
        from ..models import LoanRepaymentSummary  # adjust import

        summary = LoanRepaymentSummary.objects.get(
            loan_account_id=loan_account_id
        )

        summary.total_outstanding = 0
        summary.principal_outstanding = 0
        summary.interest_outstanding = 0
        summary.status = "CLOSED"
        summary.closed_at = timezone.now()
        summary.save()

        return {
            "success": True,
            "message": "Loan foreclosed successfully"
        }