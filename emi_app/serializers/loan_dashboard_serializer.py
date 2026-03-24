from rest_framework import serializers
from ..models import LoanEmiPayment, LoanEmiSchedule


class PaymentHistorySerializer(serializers.ModelSerializer):
    emi_number = serializers.IntegerField(source="emi_schedule.emi_number")

    class Meta:
        model = LoanEmiPayment
        fields = [
            "emi_number",
            "amount_paid",
            "principal_paid",
            "interest_paid",
            "payment_mode",
            "reference_id",
            "payment_date",
        ]


class NextEmiSerializer(serializers.ModelSerializer):
    class Meta:
        model = LoanEmiSchedule
        fields = [
            "emi_number",
            "due_date",
            "total_due",
            "paid_amount",
            "status"
        ]