import uuid
from django.db import models


class LoanExtension(models.Model):

    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
    ]

    FEE_TYPE_CHOICES = [
        ("PERCENTAGE", "Percentage"),
        ("FLAT", "Flat"),
    ]

    # 🔹 Core identifiers
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    loan_account_id = models.CharField(
        max_length=50,
        db_index=True
    )

    # 🔹 User input
    extension_months = models.PositiveIntegerField()

    base_amount = models.DecimalField(
        max_digits=15, decimal_places=2
    )

    extension_fee = models.DecimalField(
        max_digits=10, decimal_places=2
    )

    fee_type = models.CharField(
        max_length=20,
        choices=FEE_TYPE_CHOICES,
        default="PERCENTAGE",
        db_index=True
    )

    # 🔹 Calculated snapshot
    remaining_principal = models.DecimalField(
        max_digits=15, decimal_places=2
    )

    extension_amount = models.DecimalField(
        max_digits=15, decimal_places=2
    )

    new_principal = models.DecimalField(
        max_digits=15, decimal_places=2
    )

    new_emi = models.DecimalField(
        max_digits=15, decimal_places=2
    )

    new_total_periods = models.PositiveIntegerField()

    # 🔹 Extension tracking
    extension_count = models.PositiveIntegerField(default=0)

    is_active = models.BooleanField(default=True, db_index=True)

    # 🔹 Temporary schedule (JSON)
    generated_schedule = models.JSONField(
        null=True,
        blank=True
    )

    # 🔹 Workflow
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="PENDING",
        db_index=True
    )

    # 🔹 Audit
    created_by = models.CharField(
        max_length=50, null=True, blank=True
    )

    approved_by = models.CharField(
        max_length=50, null=True, blank=True
    )

    rejected_reason = models.TextField(
        null=True, blank=True
    )

    # 🔹 Timestamps
    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True
    )

    approved_at = models.DateTimeField(
        null=True,
        blank=True,
        db_index=True
    )

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.loan_account_id} - {self.status}"

    class Meta:
        db_table = "loan_extension"

        # 🔥 Default ordering (latest first)
        ordering = ["-created_at"]

        # 🔥 Composite indexes (VERY IMPORTANT)
        indexes = [
            # 🔹 Fetch extensions for a loan
            models.Index(
                fields=["loan_account_id", "status"],
                name="loan_ext_loan_status_idx"
            ),

            # 🔹 Active extensions lookup
            models.Index(
                fields=["loan_account_id", "is_active"],
                name="loan_ext_active_idx"
            ),

            # 🔹 Admin dashboard queries
            models.Index(
                fields=["status", "created_at"],
                name="loan_ext_status_created_idx"
            ),

            # 🔹 Approval tracking
            models.Index(
                fields=["approved_at"],
                name="loan_ext_approved_idx"
            ),
        ]