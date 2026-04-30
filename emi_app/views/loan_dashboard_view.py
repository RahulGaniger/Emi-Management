from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import F, Count, Q, Max, Sum
from django.utils.timezone import now
from datetime import timedelta

from ..models import LoanEmiPayment, LoanEmiSchedule, LoanRepaymentSummary


class LoanDashboardView(APIView):

    def get(self, request, loan_account_id):

        today = now().date()

        # 🔹 1. Loan Summary
        summary = LoanRepaymentSummary.objects.filter(
            loan_account_id=loan_account_id
        ).first()

        if not summary:
            return Response({
                "status": "error",
                "message": f"Loan account '{loan_account_id}' not found.",
                "code": "LOAN_NOT_FOUND"
            }, status=status.HTTP_404_NOT_FOUND)

        total_paid = (
            summary.total_principal_paid +
            summary.total_interest_paid
        )

        # 🔥 NEW: EMI COUNTS
        emi_queryset = LoanEmiSchedule.objects.filter(
            loan_account_id=loan_account_id,
            is_active=True
        )

        total_emis = emi_queryset.count()

        paid_emis = emi_queryset.filter(
            paid_amount__gte=F("total_due")
        ).count()

        unpaid_emis = total_emis - paid_emis
        progress = (paid_emis / total_emis) * 100 if total_emis > 0 else 0

        # 🔥 NEW: LAST PAYMENT DATE
        last_payment = LoanEmiSchedule.objects.filter(
            loan_account_id=loan_account_id
        ).aggregate(last_payment_date=Max("due_date"))

        summary_data = {
            "loan_account_id": summary.loan_account_id,
            "total_loan_amount": summary.total_loan_amount,
            "outstanding_amount": summary.outstanding_amount,
            "total_penalty_paid": summary.total_penalty_paid,
            "total_paid": total_paid,
            "status": summary.status,

            # 🔥 NEW FIELDS
            "total_emis": total_emis,
            "paid_emis": paid_emis,
            "unpaid_emis": unpaid_emis,
            "progress": round(progress, 2),
            "last_payment_date": last_payment["last_payment_date"],
        }

        # 🔹 2. Next EMI (first unpaid)
        next_emi = emi_queryset.filter(
            paid_amount__lt=F("total_due")
        ).order_by("emi_number").first()

        next_emi_data = None

        if next_emi:
            days_diff = (next_emi.due_date - today).days

            is_overdue = next_emi.due_date < today
            days_overdue = abs(days_diff) if is_overdue else 0
            days_left = days_diff if not is_overdue else 0

            reminder = {
                "one_week_before": days_left == 7,
                "two_days_before": days_left == 2,
            }

            next_emi_data = {
                "emi_number": next_emi.emi_number,
                "emi_id" :next_emi.id,
                "due_date": next_emi.due_date,
                "total_due": next_emi.total_due,
                "paid_amount": next_emi.paid_amount,
                "remaining_due": next_emi.total_due - next_emi.paid_amount,
                "status": next_emi.status,

                "is_overdue": is_overdue,
                "days_left": days_left,
                "days_overdue": days_overdue,
                "reminders": reminder
            }

        # 🔹 3. 🔥 TODAY DUE (VERY IMPORTANT ADDITION)
        due_emis = emi_queryset.filter(
            due_date__lte=today,
            paid_amount__lt=F("total_due")
        )

        total_due_today = 0

        for emi in due_emis:
            total_due_today += (emi.total_due - emi.paid_amount)

        # 🔹 4. 🔥 RISK INDICATOR (OPTIONAL BUT POWERFUL)
        overdue_emis = emi_queryset.filter(
            due_date__lt=today,
            paid_amount__lt=F("total_due")
        ).count()

        risk_level = "LOW"
        if overdue_emis >= 3:
            risk_level = "HIGH"
        elif overdue_emis > 0:
            risk_level = "MEDIUM"

        # 🔹 5. Payment History (last 10)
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

        # 🔹 FINAL RESPONSE
        return Response({
            "loan_summary": summary_data,
            "next_emi": next_emi_data,
            "today_due": total_due_today,
            "risk_level": risk_level,
            "payment_history": payment_history
        }, status=status.HTTP_200_OK)