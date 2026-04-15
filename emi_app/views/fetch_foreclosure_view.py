from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from ..services.foreclosure_query_service import ForeclosureService
from ..serializers import LoanForeclosureSerializer


class ForeclosureListView(APIView):

    def get(self, request):
        loan_account_id = request.query_params.get("loan_account_id")
        status_filter = request.query_params.get("status")

        queryset = ForeclosureService.get_foreclosures(
            loan_account_id=loan_account_id,
            status=status_filter
        )

        if not queryset.exists():
            return Response(
                {"message": "No foreclosure records found"},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = LoanForeclosureSerializer(queryset, many=True)

        return Response(
            {
                "count": len(serializer.data),
                "data": serializer.data
            },
            status=status.HTTP_200_OK
        )