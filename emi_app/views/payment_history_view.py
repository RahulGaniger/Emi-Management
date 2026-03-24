from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from ..models import LoanEmiPayment
from ..serializers import LoanEmiPaymentSerializer


class PaymentHistoryView(APIView):

    def get(self, request, loan_account_id):

        payments = LoanEmiPayment.objects.filter(
            loan_account_id=loan_account_id
        ).order_by("-payment_date")

        serializer = LoanEmiPaymentSerializer(payments, many=True)

        return Response(serializer.data, status=status.HTTP_200_OK)