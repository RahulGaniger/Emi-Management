from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from ..services.loan_foreclosure_payment_service import LoanForeclosurePaymentService


class LoanForeclosurePaymentView(APIView):

    def post(self, request):
        loan_account_id = request.data.get("loan_account_id")
        payment_reference = request.data.get("payment_reference")

        if not loan_account_id:
            return Response(
                {"message": "loan_account_id is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        result = LoanForeclosurePaymentService.process_payment(
            loan_account_id=loan_account_id,
            payment_reference=payment_reference
        )

        if not result["success"]:
            return Response(
                {"message": result["message"]},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            {
                "message": result["message"]
            },
            status=status.HTTP_200_OK
        )