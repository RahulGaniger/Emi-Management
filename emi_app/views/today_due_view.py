from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from ..services.get_today_due import get_today_due


class TodayDueView(APIView):

    def get(self, request, loan_account_id):
        try:
            data = get_today_due(loan_account_id)

            return Response(data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )