from rest_framework import serializers
from ..models import LoanForeclosure


class LoanForeclosureSerializer(serializers.ModelSerializer):
    class Meta:
        model = LoanForeclosure
        fields = "__all__"
        read_only_fields = [
            "id",
            "status",
            "created_at",
            "updated_at",
            "approved_at",
            "approved_by",
            "rejected_reason",
        ]

    def validate(self, data):
        """
        Only minimal validation (no calculation)
        """

        loan_account_id = data.get("loan_account_id")

        # Prevent duplicate pending foreclosure
        if LoanForeclosure.objects.filter(
            loan_account_id=loan_account_id,
            status="PENDING"
        ).exists():
            raise serializers.ValidationError(
                "Pending foreclosure already exists for this loan"
            )

        return data