# from rest_framework import serializers
# from decimal import Decimal
# from datetime import date

# from .models import (
#     LoanEmiSchedule,
#     LoanEmiPayment,
#     LoanEmiStatusHistory,
#     LoanEmiOverdue,
#     LoanEmiMandate,
#     LoanEmiReschedule,
#     LoanInterestAccrual,
#     LoanPenalty,
# )


# # ────────────────────────────────────────────────
# # Individual Model Serializers
# # ────────────────────────────────────────────────

# class LoanEmiScheduleSerializer(serializers.ModelSerializer):
#     days_until_due = serializers.SerializerMethodField(read_only=True)
#     is_overdue = serializers.SerializerMethodField(read_only=True)
#     frequency = serializers.ChoiceField(
#     choices=["monthly", "quarterly", "semiannually", "annually"],
#     default="monthly"
#     )

#     class Meta:
#         model = LoanEmiSchedule
#         fields = [
#             "schedule_id",
#             "loan_account_id",
#             "emi_no",
#             "due_date",
#             "opening_principal",
#             "principal_component",
#             "interest_component",
#             "emi_amount",
#             "closing_principal",
#             "status",
#             "days_until_due",
#             "is_overdue",
#             "frequency",
#         ]
#         read_only_fields = ["schedule_id", "loan_account_id"]

#     def get_days_until_due(self, obj):
#         if obj.due_date:
#             today = date.today()
#             delta = (obj.due_date - today).days
#             return delta
#         return None

#     def get_is_overdue(self, obj):
#         return obj.status == "OVERDUE"


# class LoanEmiPaymentSerializer(serializers.ModelSerializer):
#     payment_age_days = serializers.SerializerMethodField(read_only=True)

#     class Meta:
#         model = LoanEmiPayment
#         fields = [
#             "payment_id",
#             "loan_account_id",
#             "schedule_id",
#             "amount_paid",
#             "principal_paid",
#             "interest_paid",
#             "penalty_paid",
#             "payment_mode",
#             "payment_reference",
#             "payment_date",
#             "payment_age_days",
#         ]
#         read_only_fields = ["payment_id", "payment_date"]

#     def get_payment_age_days(self, obj):
#         if obj.payment_date:
#             return (date.today() - obj.payment_date.date()).days
#         return None


# class LoanEmiStatusHistorySerializer(serializers.ModelSerializer):
#     class Meta:
#         model = LoanEmiStatusHistory
#         fields = "__all__"
#         read_only_fields = ["history_id", "changed_at"]


# class LoanEmiOverdueSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = LoanEmiOverdue
#         fields = "__all__"
#         read_only_fields = ["overdue_id", "last_calculated_at"]


# class LoanEmiMandateSerializer(serializers.ModelSerializer):
#     days_remaining = serializers.SerializerMethodField(read_only=True)

#     class Meta:
#         model = LoanEmiMandate
#         fields = [
#             "mandate_id",
#             "loan_account_id",
#             "mandate_amount",
#             "start_date",
#             "end_date",
#             "status",
#             "last_attempt_at",
#             "days_remaining",
#         ]
#         read_only_fields = ["mandate_id", "last_attempt_at"]

#     def get_days_remaining(self, obj):
#         if obj.end_date:
#             return (obj.end_date - date.today()).days
#         return None


# class LoanEmiRescheduleSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = LoanEmiReschedule
#         fields = "__all__"
#         read_only_fields = ["reschedule_id", "approved_at"]


# class LoanInterestAccrualSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = LoanInterestAccrual
#         fields = "__all__"
#         read_only_fields = ["accrual_id"]


# class LoanPenaltySerializer(serializers.ModelSerializer):
#     class Meta:
#         model = LoanPenalty
#         fields = "__all__"
#         read_only_fields = ["penalty_id"]


# # ────────────────────────────────────────────────
# # Comprehensive Full Loan Data Serializer
# # (for the single API that returns everything)
# # ────────────────────────────────────────────────

# class FullLoanDataSerializer(serializers.Serializer):
#     loan_account_id = serializers.CharField(read_only=True)

#     # All schedules
#     schedules = LoanEmiScheduleSerializer(many=True, read_only=True)

#     # All payments
#     payments = LoanEmiPaymentSerializer(many=True, read_only=True)

#     # Status change history
#     status_history = LoanEmiStatusHistorySerializer(many=True, read_only=True)

#     # Overdue records
#     overdues = LoanEmiOverdueSerializer(many=True, read_only=True)

#     # Auto-debit mandates
#     mandates = LoanEmiMandateSerializer(many=True, read_only=True)

#     # Rescheduling history
#     reschedules = LoanEmiRescheduleSerializer(many=True, read_only=True)

#     # Interest accrual records
#     accruals = LoanInterestAccrualSerializer(many=True, read_only=True)

#     # Applied penalties
#     penalties = LoanPenaltySerializer(many=True, read_only=True)

#     # Computed summary stats (very useful for dashboard)
#     summary = serializers.SerializerMethodField()

#     def get_summary(self, obj):
#         """
#         obj here is the dict returned by get_full_loan_data() service
#         """
#         schedules = obj.get("schedules", [])
#         payments = obj.get("payments", [])

#         total_scheduled = len(schedules)
#         paid_count = sum(1 for s in schedules if s["status"] == "PAID")
#         pending_count = sum(1 for s in schedules if s["status"] == "PENDING")
#         overdue_count = sum(1 for s in schedules if s["status"] == "OVERDUE")

#         total_paid = sum(p["amount_paid"] for p in payments) if payments else Decimal("0.00")
#         total_outstanding = Decimal("0.00")
#         if schedules:
#             last_schedule = max(schedules, key=lambda s: s["emi_no"])
#             total_outstanding = last_schedule["closing_principal"]

#         return {
#             "total_installments": total_scheduled,
#             "paid_installments": paid_count,
#             "pending_installments": pending_count,
#             "overdue_installments": overdue_count,
#             "total_amount_paid": float(total_paid),
#             "estimated_outstanding": float(total_outstanding),
#             "completion_percentage": round((paid_count / total_scheduled * 100) if total_scheduled else 0, 2),
#         }


# # Optional: Input serializer for generating schedule (used in view)
# class GenerateScheduleInputSerializer(serializers.Serializer):
#     loan_account_id = serializers.CharField(max_length=30)
#     tenure_months = serializers.IntegerField(min_value=1)
#     first_due_date = serializers.DateField()
#     emi_amount = serializers.DecimalField(max_digits=14, decimal_places=2)
#     opening_principal = serializers.DecimalField(max_digits=14, decimal_places=2)
#     interest_rate = serializers.FloatField(min_value=0)


# # Optional: Input serializer for recording payment
# class RecordPaymentInputSerializer(serializers.Serializer):
#     loan_account_id = serializers.CharField(max_length=30)
#     schedule_id = serializers.CharField(max_length=12)
#     amount_paid = serializers.DecimalField(max_digits=14, decimal_places=2)
#     payment_mode = serializers.CharField(max_length=20)
#     payment_reference = serializers.CharField(max_length=100, required=False, allow_blank=True)