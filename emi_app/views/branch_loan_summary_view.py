from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from ..services.branch_loan_summary import get_branch_loan_summary


class BranchLoanSummaryView(APIView):

    def get(self, request, branch_id):
        try:
            data = get_branch_loan_summary(branch_id)

            return Response(data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )