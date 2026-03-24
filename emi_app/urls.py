from django.urls import path
from .views import (
    StoreEmiScheduleView,
    GetEmiScheduleView,
    LoanEmiPaymentView,
    LoanSummaryView,
    TodayDueView
)

urlpatterns = [
    path("api/emi/store/", StoreEmiScheduleView.as_view()),
    path("api/emi/<str:loan_account_id>/", GetEmiScheduleView.as_view()),
    path("api/pay/", LoanEmiPaymentView.as_view()),
    path("api/emi/summary/<str:loan_account_id>/", LoanSummaryView.as_view()),
    path("api/loans/today-due/<str:loan_account_id>/",TodayDueView.as_view())
]