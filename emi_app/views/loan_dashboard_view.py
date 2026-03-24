from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import F
from django.utils.timezone import now
from datetime import timedelta

from ..models import LoanEmiPayment, LoanEmiSchedule, LoanRepaymentSummary


class LoanDashboardView(APIView):

    def get(self, request, loan_account_id):

        today = now().date()

        # 🔹 1. Loan Summary
        summary = LoanRepaymentSummary.objects.get(
            loan_account_id=loan_account_id
        )

        total_paid = (
            summary.total_principal_paid +
            summary.total_interest_paid
        )

        summary_data = {
            "loan_account_id": summary.loan_account_id,
            "total_loan_amount": summary.total_loan_amount,
            "outstanding_amount": summary.outstanding_amount,
            "total_paid": total_paid,
            # "next_due_date": summary.next_due_date,
            "status": summary.status,
        }

        # 🔹 2. Next EMI (first unpaid)
        next_emi = LoanEmiSchedule.objects.filter(
            loan_account_id=loan_account_id,
            paid_amount__lt=F("total_due"),
            is_active=True
        ).order_by("emi_number").first()
        next_due_date = next_emi.due_date if next_emi else None

        next_emi_data = None

        if next_emi:
            days_diff = (next_emi.due_date - today).days

            is_overdue = next_emi.due_date < today
            days_overdue = abs(days_diff) if is_overdue else 0
            days_left = days_diff if not is_overdue else 0

            # 🔔 Reminder logic
            reminder = {
                "one_week_before": days_left == 7,
                "two_days_before": days_left == 2,
            }

            next_emi_data = {
                "emi_number": next_emi.emi_number,
                "due_date": next_emi.due_date,
                "total_due": next_emi.total_due,
                "paid_amount": next_emi.paid_amount,
                "remaining_due": next_emi.total_due - next_emi.paid_amount,
                "status": next_emi.status,

                # 🔥 Advanced fields
                "is_overdue": is_overdue,
                "days_left": days_left,
                "days_overdue": days_overdue,
                "reminders": reminder
            }

        # 🔹 3. Payment History (last 10)
        payments = LoanEmiPayment.objects.filter(
            loan_account_id=loan_account_id
        ).order_by("-payment_date")[:10]

        payment_history = []

        for p in payments:
            payment_history.append({
                "emi_number": p.emi_schedule.emi_number,
                "amount_paid": p.amount_paid,
                "principal_paid": p.principal_paid,
                "interest_paid": p.interest_paid,
                "late_fee_paid": p.late_fee_paid,
                "payment_mode": p.payment_mode,
                "reference_id": p.reference_id,
                "payment_date": p.payment_date,
            })

        # 🔹 4. Response
        return Response({
            "loan_summary": summary_data,
            "next_emi": next_emi_data,
            "payment_history": payment_history
        }, status=status.HTTP_200_OK)