from rest_framework.views import APIView
from ..services.loan_portfolio_service import get_portfolio_overview
from rest_framework.response import Response


#------------------- Loan Portfolio Overview API -------------------
class LoanPortfolioOverviewView(APIView):

    def get(self, request):
        try:
            data = get_portfolio_overview()
            return Response(data)

        except Exception as e:
            return Response({"error": str(e)}, status=400)