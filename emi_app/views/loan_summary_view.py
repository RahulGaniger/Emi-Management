from ..models import LoanRepaymentSummary
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

class LoanSummaryView(APIView):

    def get(self, request, loan_account_id):
        try:
            summary = LoanRepaymentSummary.objects.get(
                loan_account_id=loan_account_id
            )

            data = {
                "loan_account_id": summary.loan_account_id,
                "total_loan_amount": summary.total_loan_amount,
                "total_paid": summary.total_amount_paid,
                "outstanding_amount": summary.outstanding_amount,
                "outstanding_principal": summary.outstanding_principal,
                "next_due_date": summary.next_due_date,
                "status": summary.status,
            }

            return Response(data, status=status.HTTP_200_OK)

        except LoanRepaymentSummary.DoesNotExist:
            return Response(
                {"error": "Loan not found"},
                status=status.HTTP_404_NOT_FOUND
            )