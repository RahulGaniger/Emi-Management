from rest_framework import serializers
from ..models import LoanExtension


class LoanExtensionSerializer(serializers.ModelSerializer):

    class Meta:
        model = LoanExtension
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
        Prevent multiple pending extensions for same loan
        """

        loan_account_id = data.get("loan_account_id")

        if LoanExtension.objects.filter(
            loan_account_id=loan_account_id,
            status="PENDING"
        ).exists():
            raise serializers.ValidationError(
                "Pending extension already exists for this loan"
            )

        return data