from django.db import models
from .loan_emi_schedule import LoanEmiSchedule

class LoanEmiPayment(models.Model):

    id = models.BigAutoField(primary_key=True)

    loan_account_id = models.CharField(max_length=30, db_index=True)

    emi_schedule = models.ForeignKey(
        LoanEmiSchedule,
        on_delete=models.CASCADE,
        related_name="payments"
    )

    amount_paid = models.DecimalField(max_digits=14, decimal_places=2)

    payment_date = models.DateTimeField(db_index=True)

    payment_mode = models.CharField(
        max_length=20,
        choices=[
            ("UPI", "UPI"),
            ("BANK_TRANSFER", "BANK_TRANSFER"),
            ("AUTO_DEBIT", "AUTO_DEBIT"),
            ("CARD", "CARD"),
        ]
    )

    reference_id = models.CharField(max_length=100)

    # split tracking (VERY IMPORTANT)
    principal_paid = models.DecimalField(max_digits=14, decimal_places=2)
    interest_paid = models.DecimalField(max_digits=14, decimal_places=2)
    late_fee_paid = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    total_due_paid = models.DecimalField(max_digits=14, decimal_places=2)  # for reconciliation

    # optional but useful
    is_reversed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "loan_emi_payments"
        indexes = [
            models.Index(fields=["loan_account_id", "payment_date"]),
        ]