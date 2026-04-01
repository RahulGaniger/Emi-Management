from ..models import LoanEmiSchedule
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

class GetEmiScheduleView(APIView):

    def get(self, request, loan_account_id):
        try:
            emis = LoanEmiSchedule.objects.filter(
                loan_account_id=loan_account_id,
                is_active=True
            ).order_by("emi_number")

            data = [
                {
                    "emi_id": emi.id,
                    "loan_account_id": emi.loan_account_id,
                    "emi_number": emi.emi_number,
                    "due_date": emi.due_date,
                    "emi_amount": emi.emi_amount,
                    "total_due": emi.total_due,
                    "paid_amount": emi.paid_amount,
                    "status": emi.status,
                    "outstanding_amount": emi.outstanding_balance,
                    "interest_amount": emi.interest_paid,
                    "principal_amount": emi.principal_paid,
                    "carry_forward_amount": emi.carry_forward_due,
                    "late_fee": emi.late_fee,
                    "actual_payment_date": emi.actual_payment_date,
                    "is_active": emi.is_active,
                }
                for emi in emis
            ]

            return Response(data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )