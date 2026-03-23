from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from ..services.store_emi_schedule import store_emi_schedule


class StoreEmiScheduleView(APIView):

    def post(self, request):
        try:
            store_emi_schedule(request.data)

            return Response(
                {"message": "EMI schedule stored successfully"},
                status=status.HTTP_201_CREATED
            )

        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )