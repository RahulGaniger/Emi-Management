from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from ..services.loan_extension_query_service import LoanExtensionService
from ..serializers import LoanExtensionSerializer


class LoanExtensionListView(APIView):

    def get(self, request):
        loan_account_id = request.query_params.get("loan_account_id")
        status_filter = request.query_params.get("status")

        queryset = LoanExtensionService.get_extensions(
            loan_account_id=loan_account_id,
            status=status_filter
        )

        if not queryset.exists():
            return Response(
                {"message": "No loan extension records found"},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = LoanExtensionSerializer(queryset, many=True)

        return Response(
            {
                "count": len(serializer.data),
                "data": serializer.data
            },
            status=status.HTTP_200_OK
        )