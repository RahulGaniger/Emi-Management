from django.utils import timezone
from ..models import LoanExtension


class LoanExtensionActionService:

    @staticmethod
    def process_action(loan_account_id, action, admin, reason=None):
        try:
            extension = LoanExtension.objects.get(loan_account_id=loan_account_id)
        except LoanExtension.DoesNotExist:
            return {
                "success": False,
                "message": "extension not found"
            }

        # 🔴 State validation
        if extension.status != "PENDING":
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
            extension.status = "APPROVED"
            extension.approved_by = admin
            extension.approved_at = timezone.now()
            extension.rejected_reason = None

        # ❌ REJECT
        elif action == "REJECT":
            if not reason:
                return {
                    "success": False,
                    "message": "Rejection reason is required"
                }

            extension.status = "REJECTED"
            extension.rejected_reason = reason
            extension.approved_by = admin
            extension.approved_at = timezone.now()

        extension.save()

        return {
            "success": True,
            "data": {
                "loan_account_id": extension.loan_account_id,
                "status": extension.status,
                "approved_by": extension.approved_by,
                "approved_at": extension.approved_at,
                "reason": extension.rejected_reason
            }
        }