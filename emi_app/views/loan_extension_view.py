from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from ..serializers import LoanExtensionSerializer


class ApplyLoanExtensionView(APIView):

    def post(self, request):
        serializer = LoanExtensionSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save(
                created_by=str(request.user)
                if request.user.is_authenticated
                else None
            )

            return Response(
                {
                    "message": "Loan extension request stored successfully",
                    "data": serializer.data
                },
                status=status.HTTP_201_CREATED
            )

        return Response(
            {
                "message": "Validation failed",
                "errors": serializer.errors
            },
            status=status.HTTP_400_BAD_REQUEST
        )