from django.urls import path
from .views import (
    StoreEmiScheduleView,
    GetEmiScheduleView,
    LoanEmiPaymentView,
    LoanSummaryView,
    TodayDueView,
    PaymentHistoryView,
    LoanDashboardView,
    LoanPortfolioOverviewView,
    BranchLoanSummaryView,
    CustomerLendingAccountsView,
    ApplyForeclosureView,
    ApplyLoanExtensionView,
    ForeclosureActionView,
    ForeclosureListView, LoanExtensionListView, LoanExtensionActionView, LoanForeclosurePaymentView
)

urlpatterns = [
    path("api/emi/store/", StoreEmiScheduleView.as_view()),
    path("api/emi/<str:loan_account_id>/", GetEmiScheduleView.as_view()),
    path("api/pay/", LoanEmiPaymentView.as_view()),
    path("api/emi/summary/<str:loan_account_id>/", LoanSummaryView.as_view()),
    path("api/loans/today-due/<str:loan_account_id>/",TodayDueView.as_view()),
    path("api/payments/history/<str:loan_account_id>/", PaymentHistoryView.as_view()),
    path("api/loans/dashboard/<str:loan_account_id>/", LoanDashboardView.as_view()),
    path("api/loans/portfolio-overview/", LoanPortfolioOverviewView.as_view()),
    path("api/loans/branch-summary/<str:branch_id>/", BranchLoanSummaryView.as_view()),
    path("api/customers/<str:customer_id>/lending-accounts/", CustomerLendingAccountsView.as_view()),
    path("foreclosure/apply/", ApplyForeclosureView.as_view()),
    path("loan-extension/apply/", ApplyLoanExtensionView.as_view()),
    path("foreclosure/action/<str:loan_account_id>/", ForeclosureActionView.as_view()),
    path("foreclosure/data/", ForeclosureListView.as_view()),
    path("loan-extension/data/", LoanExtensionListView.as_view()),
    path("loan-extension/action/<str:loan_account_id>/", LoanExtensionActionView.as_view()),
    path("foreclosure/pay/", LoanForeclosurePaymentView.as_view())
]