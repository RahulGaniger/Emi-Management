# emi/urls.py
from django.urls import path

from . import views

urlpatterns = [
    # Main dashboard endpoint - everything in one call
    path("<str:loan_account_id>/full-data/", views.get_loan_full_data, name="loan-full-data"),

    # Create schedule
    path("generate-schedule/", views.generate_emi_schedule, name="generate-schedule"),

    # Record payment
    path("record-payment/", views.record_payment, name="record-payment"),

    # Optional - paginated lists
    path("<str:loan_account_id>/payments/", views.list_payments, name="loan-payments"),
    path("<str:loan_account_id>/schedules/", views.list_schedules, name="loan-schedules"),
]