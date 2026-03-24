from rest_framework import serializers
from ..models import LoanEmiPayment


class LoanEmiPaymentSerializer(serializers.ModelSerializer):
    emi_number = serializers.IntegerField(source="emi_schedule.emi_number")

    class Meta:
        model = LoanEmiPayment
        fields = [
            "id",
            "emi_schedule_id",
            "loan_account_id",
            "emi_number",
            "amount_paid",
            "principal_paid",
            "interest_paid",
            "late_fee_paid",
            "total_due_paid",
            "is_reversed",
            "payment_mode",
            "reference_id",
            "payment_date",
        ]