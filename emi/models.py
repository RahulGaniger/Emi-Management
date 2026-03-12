from django.db import models
import random


# ==============================
# ID GENERATORS
# ==============================
#
def generate_schedule_id():
    return "SCH" + str(random.randint(10000000, 99999999))


def generate_payment_id():
    return "PAY" + str(random.randint(10000000, 99999999))


def generate_history_id():
    return "HIS" + str(random.randint(10000000, 99999999))


def generate_overdue_id():
    return "OVD" + str(random.randint(10000000, 99999999))


def generate_mandate_id():
    return "MAN" + str(random.randint(10000000, 99999999))


def generate_reschedule_id():
    return "RES" + str(random.randint(10000000, 99999999))


def generate_accrual_id():
    return "ACC" + str(random.randint(10000000, 99999999))


def generate_penalty_id():
    return "PEN" + str(random.randint(10000000, 99999999))


# ==============================
# EMI SCHEDULE
# ==============================

class LoanEmiSchedule(models.Model):

    schedule_id = models.CharField(primary_key=True, max_length=12, editable=False)

    loan_account_id = models.CharField(max_length=30, db_index=True)

    emi_no = models.IntegerField()

    due_date = models.DateField()

    opening_principal = models.DecimalField(max_digits=14, decimal_places=2)

    principal_component = models.DecimalField(max_digits=14, decimal_places=2)

    interest_component = models.DecimalField(max_digits=14, decimal_places=2)

    emi_amount = models.DecimalField(max_digits=14, decimal_places=2)

    closing_principal = models.DecimalField(max_digits=14, decimal_places=2)

    status = models.CharField(
        max_length=20,
        choices=[
            ("PENDING", "PENDING"),
            ("PAID", "PAID"),
            ("OVERDUE", "OVERDUE"),
        ],
        default="PENDING",
        db_index=True
    )

    class Meta:
        db_table = "loan_emi_schedule"

    def save(self, *args, **kwargs):
        if not self.schedule_id:
            self.schedule_id = generate_schedule_id()
        super().save(*args, **kwargs)


# ==============================
# EMI PAYMENTS
# ==============================

class LoanEmiPayment(models.Model):

    payment_id = models.CharField(primary_key=True, max_length=12, editable=False)

    loan_account_id = models.CharField(max_length=30, db_index=True)

    schedule_id = models.CharField(max_length=30, db_index=True)

    amount_paid = models.DecimalField(max_digits=14, decimal_places=2)

    principal_paid = models.DecimalField(max_digits=14, decimal_places=2)

    interest_paid = models.DecimalField(max_digits=14, decimal_places=2)

    penalty_paid = models.DecimalField(max_digits=14, decimal_places=2, default=0)

    payment_mode = models.CharField(max_length=20)

    payment_reference = models.CharField(max_length=100)

    payment_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "loan_emi_payments"

    def save(self, *args, **kwargs):
        if not self.payment_id:
            self.payment_id = generate_payment_id()
        super().save(*args, **kwargs)


# ==============================
# EMI STATUS HISTORY
# ==============================

class LoanEmiStatusHistory(models.Model):

    history_id = models.CharField(primary_key=True, max_length=12, editable=False)

    loan_account_id = models.CharField(max_length=30, db_index=True)

    schedule_id = models.CharField(max_length=30)

    old_status = models.CharField(max_length=20)

    new_status = models.CharField(max_length=20)

    changed_by = models.CharField(max_length=50)

    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "loan_emi_status_history"

    def save(self, *args, **kwargs):
        if not self.history_id:
            self.history_id = generate_history_id()
        super().save(*args, **kwargs)


# ==============================
# EMI OVERDUES
# ==============================

class LoanEmiOverdue(models.Model):

    overdue_id = models.CharField(primary_key=True, max_length=12, editable=False)

    loan_account_id = models.CharField(max_length=30, db_index=True)

    schedule_id = models.CharField(max_length=30)

    days_overdue = models.IntegerField()

    overdue_amount = models.DecimalField(max_digits=14, decimal_places=2)

    dpd_bucket = models.CharField(max_length=20)

    last_calculated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "loan_emi_overdues"

    def save(self, *args, **kwargs):
        if not self.overdue_id:
            self.overdue_id = generate_overdue_id()
        super().save(*args, **kwargs)


# ==============================
# EMI MANDATES
# ==============================

class LoanEmiMandate(models.Model):

    mandate_id = models.CharField(primary_key=True, max_length=12, editable=False)

    loan_account_id = models.CharField(max_length=30, db_index=True)

    mandate_amount = models.DecimalField(max_digits=14, decimal_places=2)

    start_date = models.DateField()

    end_date = models.DateField()

    status = models.CharField(max_length=20)

    last_attempt_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "loan_emi_mandates"

    def save(self, *args, **kwargs):
        if not self.mandate_id:
            self.mandate_id = generate_mandate_id()
        super().save(*args, **kwargs)


# ==============================
# EMI RESCHEDULE
# ==============================

class LoanEmiReschedule(models.Model):

    reschedule_id = models.CharField(primary_key=True, max_length=12, editable=False)

    loan_account_id = models.CharField(max_length=30, db_index=True)

    old_tenure = models.IntegerField()

    new_tenure = models.IntegerField()

    reason = models.TextField()

    approved_by = models.CharField(max_length=50)

    approved_at = models.DateTimeField()

    class Meta:
        db_table = "loan_emi_reschedules"

    def save(self, *args, **kwargs):
        if not self.reschedule_id:
            self.reschedule_id = generate_reschedule_id()
        super().save(*args, **kwargs)


# ==============================
# INTEREST ACCRUAL
# ==============================

class LoanInterestAccrual(models.Model):

    accrual_id = models.CharField(primary_key=True, max_length=12, editable=False)

    loan_account_id = models.CharField(max_length=30, db_index=True)

    accrual_date = models.DateField()

    principal_balance = models.DecimalField(max_digits=14, decimal_places=2)

    interest_rate = models.DecimalField(max_digits=5, decimal_places=2)

    interest_amount = models.DecimalField(max_digits=14, decimal_places=2)

    posted = models.BooleanField(default=False)

    class Meta:
        db_table = "loan_interest_accrual"

    def save(self, *args, **kwargs):
        if not self.accrual_id:
            self.accrual_id = generate_accrual_id()
        super().save(*args, **kwargs)


# ==============================
# PENALTIES
# ==============================

class LoanPenalty(models.Model):

    penalty_id = models.CharField(primary_key=True, max_length=12, editable=False)

    loan_account_id = models.CharField(max_length=30, db_index=True)

    schedule_id = models.CharField(max_length=30)

    penalty_amount = models.DecimalField(max_digits=14, decimal_places=2)

    penalty_reason = models.CharField(max_length=100)

    penalty_date = models.DateField()

    status = models.CharField(max_length=20)

    class Meta:
        db_table = "loan_penalties"

    def save(self, *args, **kwargs):
        if not self.penalty_id:
            self.penalty_id = generate_penalty_id()
        super().save(*args, **kwargs)