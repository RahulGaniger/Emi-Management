from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from ..services.loan_extension_action_service import LoanExtensionActionService


class LoanExtensionActionView(APIView):

    def post(self, request, loan_account_id):
        action = request.data.get("action")
        admin = request.data.get("admin", "ADMIN")
        reason = request.data.get("reason")

        result = LoanExtensionActionService.process_action(
            loan_account_id=loan_account_id,
            action=action,
            admin=admin,
            reason=reason
        )

        if not result["success"]:
            return Response(
                {"message": result["message"]},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            {
                "message": "Action completed successfully",
                "data": result["data"]
            },
            status=status.HTTP_200_OK
        )