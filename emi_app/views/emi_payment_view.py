from ..services.emi_payment import make_payment
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

class LoanEmiPaymentView(APIView):

    def post(self, request):
        try:
            make_payment(request.data)

            return Response(
                {"message": "Payment successful"},
                status=status.HTTP_200_OK
            )

        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        