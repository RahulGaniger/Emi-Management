from django.db import models

class LoanRepaymentSummary(models.Model):

    loan_account_id = models.CharField(primary_key=True, max_length=30)

    total_loan_amount = models.DecimalField(max_digits=14, decimal_places=2)

    total_principal_paid = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    total_interest_paid = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    total_penalty_paid = models.DecimalField(max_digits=14, decimal_places=2, default=0)

    total_amount_paid = models.DecimalField(max_digits=14, decimal_places=2, default=0)

    outstanding_principal = models.DecimalField(max_digits=14, decimal_places=2)
    outstanding_amount = models.DecimalField(max_digits=14, decimal_places=2)

    next_due_date = models.DateField(null=True, blank=True)

    status = models.CharField(
        max_length=20,
        choices=[
            ("ACTIVE", "ACTIVE"),
            ("CLOSED", "CLOSED"),
            ("FORECLOSED", "FORECLOSED"),
        ],
        default="ACTIVE",
        db_index=True
    )

    last_payment_date = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "loan_repayment_summary"