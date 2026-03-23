from django.urls import path
from .views import (
    LoanEmiScheduleView,
    LoanEmiPaymentView,
    LoanSummaryView,
)

urlpatterns = [
    path("api/v1/loans/emi/store/", LoanEmiScheduleView.as_view()),
    path("api/v1/loans/<str:loan_account_id>/emi/", LoanEmiScheduleView.as_view()),
    path("api/v1/loans/emi/pay/", LoanEmiPaymentView.as_view()),
    path("api/v1/loans/<str:loan_account_id>/summary/", LoanSummaryView.as_view()),
]