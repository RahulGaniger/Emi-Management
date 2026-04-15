from ..models import LoanForeclosure


class ForeclosureService:

    @staticmethod
    def get_foreclosures(loan_account_id=None, status=None):
        queryset = LoanForeclosure.objects.all()

        if loan_account_id:
            queryset = queryset.filter(loan_account_id=loan_account_id)

        if status:
            queryset = queryset.filter(status=status)

        return queryset.order_by("-created_at")