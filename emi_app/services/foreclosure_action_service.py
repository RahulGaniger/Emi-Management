from django.utils import timezone
from ..models import LoanForeclosure


class ForeclosureActionService:

    @staticmethod
    def process_action(loan_account_id, action, admin, reason=None):
        try:
            foreclosure = LoanForeclosure.objects.get(loan_account_id=loan_account_id)
        except LoanForeclosure.DoesNotExist:
            return {
                "success": False,
                "message": "Foreclosure not found"
            }

        # 🔴 State validation
        if foreclosure.status != "PENDING":
            return {
                "success": False,
                "message": "Action allowed only on pending requests"
            }

        if action not in ["APPROVE", "REJECT"]:
            return {
                "success": False,
                "message": "Invalid action"
            }

        # ✅ APPROVE
        if action == "APPROVE":
            foreclosure.status = "APPROVED"
            foreclosure.approved_by = admin
            foreclosure.approved_at = timezone.now()
            foreclosure.rejected_reason = None

        # ❌ REJECT
        elif action == "REJECT":
            if not reason:
                return {
                    "success": False,
                    "message": "Rejection reason is required"
                }

            foreclosure.status = "REJECTED"
            foreclosure.rejected_reason = reason
            foreclosure.approved_by = admin
            foreclosure.approved_at = timezone.now()

        foreclosure.save()

        return {
            "success": True,
            "data": {
                "loan_account_id": foreclosure.loan_account_id,
                "status": foreclosure.status,
                "approved_by": foreclosure.approved_by,
                "approved_at": foreclosure.approved_at,
                "reason": foreclosure.rejected_reason
            }
        }