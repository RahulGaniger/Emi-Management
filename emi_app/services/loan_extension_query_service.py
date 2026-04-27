from ..models import LoanExtension


class LoanExtensionService:

    @staticmethod
    def get_extensions(loan_account_id=None, status=None):
        queryset = LoanExtension.objects.all()

        if loan_account_id:
            queryset = queryset.filter(loan_account_id=loan_account_id)

        if status:
            queryset = queryset.filter(status=status)

        return queryset.order_by("-created_at")