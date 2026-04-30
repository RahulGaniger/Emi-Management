from django.db import models


class LoanEmiSchedule(models.Model):

    id = models.BigAutoField(primary_key=True)

    loan_account_id = models.CharField(max_length=30, db_index=True)

    emi_number = models.IntegerField()

    due_date = models.DateField(db_index=True)

    # EMI breakdown (from engine)
    emi_amount = models.DecimalField(max_digits=14, decimal_places=2)

    principal_amount = models.DecimalField(max_digits=14, decimal_places=2)
    interest_amount = models.DecimalField(max_digits=14, decimal_places=2)

    principal_paid = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    interest_paid = models.DecimalField(max_digits=14, decimal_places=2, default=0)

    outstanding_balance = models.DecimalField(max_digits=14, decimal_places=2)

    # 🔥 IMPORTANT (from your API response)
    total_due = models.DecimalField(max_digits=14, decimal_places=2)
    carry_forward_due = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    late_fee = models.DecimalField(max_digits=14, decimal_places=2, default=0)

    # Payment tracking
    paid_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    actual_payment_date = models.DateField(null=True, blank=True)

    status = models.CharField(
        max_length=20,
        choices=[
            ("UPCOMING", "UPCOMING"),
            ("ON_TIME", "ON_TIME"),
            ("LATE", "LATE"),
            ("MISSED", "MISSED"),
        ],
        default="UPCOMING",
        db_index=True
    )

    # System fields
    is_active = models.BooleanField(default=True)  # useful for reschedule
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "loan_emi_schedule"
        unique_together = ("loan_account_id", "emi_number")
        indexes = [
            models.Index(fields=["loan_account_id", "status"]),
        ]