# loans/services.py
from decimal import Decimal
from datetime import date, timedelta
from typing import Dict, List, Optional

from django.db import transaction
from django.utils import timezone
from dateutil.relativedelta import relativedelta

from .models import (
    LoanEmiSchedule,
    LoanEmiPayment,
    LoanEmiStatusHistory,
    LoanEmiOverdue,
    LoanEmiMandate,
    LoanEmiReschedule,
    LoanInterestAccrual,
    LoanPenalty,
)

FREQUENCY_MAP = {
    "monthly": 1,
    "quarterly": 3,
    "semiannually": 6,
    "annually": 12,
}

def get_frequency_gap(frequency: str) -> int:
    """
    Converts frequency string into month gap
    """
    if not frequency:
        return 1

    freq = frequency.lower()

    if freq not in FREQUENCY_MAP:
        raise ValueError(f"Invalid frequency: {frequency}")

    return FREQUENCY_MAP[freq]

def create_emi_schedule(
    loan_account_id: str,
    tenure_months: int,
    first_due_date: date,
    emi_amount: Decimal,
    opening_principal: Decimal,
    interest_rate: float,  # annual percentage
    frequency: str,
) -> List[LoanEmiSchedule]:
    """
    Generates full EMI schedule for a loan
    """
    schedules = []
    current_principal = opening_principal
    monthly_rate = Decimal(interest_rate) / Decimal(1200)  # monthly rate

    with transaction.atomic():
        frequency_gap = FREQUENCY_MAP.get(frequency, 1)

        for emi_no in range(1, tenure_months + 1):

            interest_this_period = current_principal * monthly_rate * frequency_gap

            principal_this_period = emi_amount - interest_this_period

            if principal_this_period > current_principal:
                principal_this_period = current_principal
                emi_amount = principal_this_period + interest_this_period

            closing_principal = current_principal - principal_this_period

            due_date = first_due_date + relativedelta(months=frequency_gap * (emi_no - 1))

            schedule = LoanEmiSchedule.objects.create(
                loan_account_id=loan_account_id,
                emi_no=emi_no,
                due_date=due_date,
                opening_principal=current_principal,
                principal_component=principal_this_period,
                interest_component=interest_this_period,
                emi_amount=emi_amount,
                closing_principal=closing_principal,
                status="PENDING",
            )
            schedules.append(schedule)

            current_principal = closing_principal

            if current_principal <= 0:
                break

    return schedules


def record_emi_payment(
    loan_account_id: str,
    schedule_id: str,
    amount_paid: Decimal,
    payment_mode: str,
    payment_reference: str,
) -> LoanEmiPayment:

    with transaction.atomic():

        try:
            schedule = LoanEmiSchedule.objects.select_for_update().get(
                schedule_id=schedule_id,
                loan_account_id=loan_account_id,
            )
        except LoanEmiSchedule.DoesNotExist:
            raise ValueError("Schedule not found")

        if schedule.status == "PAID":
            raise ValueError("This installment is already paid")

        payment = LoanEmiPayment.objects.create(
            loan_account_id=loan_account_id,
            schedule_id=schedule_id,
            amount_paid=amount_paid,
            principal_paid=schedule.principal_component,
            interest_paid=schedule.interest_component,
            payment_mode=payment_mode,
            payment_reference=payment_reference,
        )

        old_status = schedule.status
        schedule.status = "PAID"
        schedule.save()

        LoanEmiStatusHistory.objects.create(
            loan_account_id=loan_account_id,
            schedule_id=schedule_id,
            old_status=old_status,
            new_status="PAID",
            changed_by="SYSTEM",
        )

        return payment

def get_full_loan_data(loan_account_id: str) -> Dict:
    """
    Returns comprehensive data for frontend dashboard in one call
    """
    schedules = LoanEmiSchedule.objects.filter(loan_account_id=loan_account_id).order_by("emi_no")
    payments = LoanEmiPayment.objects.filter(loan_account_id=loan_account_id).order_by("-payment_date")
    overdues = LoanEmiOverdue.objects.filter(loan_account_id=loan_account_id)
    penalties = LoanPenalty.objects.filter(loan_account_id=loan_account_id)
    mandates = LoanEmiMandate.objects.filter(loan_account_id=loan_account_id)
    reschedules = LoanEmiReschedule.objects.filter(loan_account_id=loan_account_id)
    accruals = LoanInterestAccrual.objects.filter(loan_account_id=loan_account_id)

    return {
        "loan_account_id": loan_account_id,
        "schedules": [s.__dict__ for s in schedules],
        "payments": [p.__dict__ for p in payments],
        "overdues": [o.__dict__ for o in overdues],
        "penalties": [p.__dict__ for p in penalties],
        "mandates": [m.__dict__ for m in mandates],
        "reschedules": [r.__dict__ for r in reschedules],
        "accruals": [a.__dict__ for a in accruals],
        "summary": {
            "total_scheduled": len(schedules),
            "paid_count": len([s for s in schedules if s.status == "PAID"]),
            "pending_count": len([s for s in schedules if s.status == "PENDING"]),
            "overdue_count": len([s for s in schedules if s.status == "OVERDUE"]),
        }
    }