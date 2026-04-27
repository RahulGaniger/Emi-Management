import uuid
from django.db import models


class LoanForeclosure(models.Model):

    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
        ("COMPLETED", "Completed"),
    ]

    FEE_TYPE_CHOICES = [
        ("PERCENTAGE", "Percentage"),
        ("FLAT", "Flat"),
    ]

    BASE_CHOICES = [
        ("OUTSTANDING", "Outstanding"),
        ("PRINCIPAL", "Principal"),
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

    # 🔹 Input parameters
    base_amount = models.DecimalField(
        max_digits=15,
        decimal_places=2
    )  # principal or outstanding

    foreclosure_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    foreclosure_fee_type = models.CharField(
        max_length=20,
        choices=FEE_TYPE_CHOICES,
        default="PERCENTAGE",
        db_index=True
    )

    foreclosure_fee_base = models.CharField(
        max_length=20,
        choices=BASE_CHOICES,
        default="OUTSTANDING"
    )

    # 🔹 Calculated snapshot
    outstanding_amount = models.DecimalField(
        max_digits=15,
        decimal_places=2
    )

    foreclosure_amount = models.DecimalField(
        max_digits=15,
        decimal_places=2
    )

    total_payable = models.DecimalField(
        max_digits=15,
        decimal_places=2
    )

    

    # 🔹 Workflow
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="PENDING",
        db_index=True
    )

    is_active = models.BooleanField(default=True, db_index=True)

    # 🔹 Audit fields
    created_by = models.CharField(
        max_length=50,
        null=True,
        blank=True
    )

    approved_by = models.CharField(
        max_length=50,
        null=True,
        blank=True
    )

    rejected_reason = models.TextField(
        null=True,
        blank=True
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
        db_table = "loan_foreclosure"
        ordering = ["-created_at"]

        indexes = [
            models.Index(
                fields=["loan_account_id", "status"],
                name="lf_loan_status_idx"
            ),

            models.Index(
                fields=["loan_account_id", "is_active"],
                name="lf_active_idx"
            ),

            models.Index(
                fields=["status", "created_at"],
                name="lf_status_created_idx"
            ),

            models.Index(
                fields=["approved_at"],
                name="lf_approved_idx"
            ),
        ]

        constraints = [
            models.UniqueConstraint(
                fields=["loan_account_id"],
                condition=models.Q(status="PENDING"),
                name="lf_unique_pending"
            )
        ]