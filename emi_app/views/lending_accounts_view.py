from rest_framework.views import APIView
from rest_framework.response import Response
from ..services.get_customer_lending_accounts import get_customer_lending_accounts

class CustomerLendingAccountsView(APIView):

    def get(self, request, customer_id):
        try:
            data = get_customer_lending_accounts(customer_id)
            return Response(data)
        except Exception as e:
            return Response({"error": str(e)}, status=400)