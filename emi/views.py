# loans/views.py
from datetime import date
from decimal import Decimal

from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated  # ← optional: require login
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination

from .models import LoanEmiSchedule, LoanEmiPayment
from .serializers import (
    LoanEmiScheduleSerializer,
    LoanEmiPaymentSerializer,
    FullLoanDataSerializer,
    GenerateScheduleInputSerializer,
    RecordPaymentInputSerializer,
)
from .services import (
    create_emi_schedule,
    record_emi_payment,
    get_full_loan_data,
)


class StandardResultsSetPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


@api_view(["POST"])
# @permission_classes([IsAuthenticated])  # Uncomment if you want to require login
def generate_emi_schedule(request):
    """
    Create full EMI schedule for a loan account.

    POST /api/loans/generate-schedule/

    Example payload:
    {
        "loan_account_id": "LN-123456",
        "tenure_months": 36,
        "first_due_date": "2025-11-15",
        "emi_amount": 2450.00,
        "opening_principal": 250000.00,
        "interest_rate": 9.5
    }
    """
    serializer = GenerateScheduleInputSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    validated_data = serializer.validated_data

    try:
        schedules = create_emi_schedule(
            loan_account_id=validated_data["loan_account_id"],
            tenure_months=validated_data["tenure_months"],
            first_due_date=validated_data["first_due_date"],
            emi_amount=validated_data["emi_amount"],
            opening_principal=validated_data["opening_principal"],
            interest_rate=validated_data["interest_rate"],
            frequency=validated_data["frequency"],
        )

        response_serializer = LoanEmiScheduleSerializer(schedules, many=True)
        return Response(
            {
                "message": f"EMI schedule created successfully for {len(schedules)} installments",
                "data": response_serializer.data,
            },
            status=status.HTTP_201_CREATED,
        )

    except ValueError as ve:
        return Response({"error": str(ve)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response(
            {"error": "Failed to generate schedule", "detail": str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


@api_view(["POST"])
# @permission_classes([IsAuthenticated])
def record_payment(request):
    """
    Record a payment against a specific EMI schedule.

    POST /api/loans/record-payment/

    Example payload:
    {
        "loan_account_id": "LN-123456",
        "schedule_id": "SCH12345678",
        "amount_paid": 2450.00,
        "payment_mode": "UPI",
        "payment_reference": "UPI123456789"
    }
    """
    serializer = RecordPaymentInputSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    validated_data = serializer.validated_data

    try:
        payment = record_emi_payment(
            loan_account_id=validated_data["loan_account_id"],
            schedule_id=validated_data["schedule_id"],
            amount_paid=validated_data["amount_paid"],
            payment_mode=validated_data["payment_mode"],
            payment_reference=validated_data.get("payment_reference", ""),
        )

        response_serializer = LoanEmiPaymentSerializer(payment)
        return Response(
            {
                "message": "Payment recorded successfully",
                "payment": response_serializer.data,
            },
            status=status.HTTP_201_CREATED,
        )

    except ValueError as ve:
        return Response({"error": str(ve)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response(
            {"error": "Failed to record payment", "detail": str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


@api_view(["GET"])
# @permission_classes([IsAuthenticated])
def get_loan_full_data(request, loan_account_id):
    """
    Retrieve complete loan data for a given loan account in one response.
    Includes schedules, payments, overdues, penalties, mandates, reschedules, accruals.

    GET /api/loans/<loan_account_id>/full-data/
    """
    try:
        raw_data = get_full_loan_data(loan_account_id)

        # Optional: add query param filtering (example)
        status_filter = request.query_params.get("status")
        if status_filter:
            raw_data["schedules"] = [
                s for s in raw_data.get("schedules", []) if s["status"] == status_filter.upper()
            ]

        serializer = FullLoanDataSerializer(raw_data)
        return Response(serializer.data)

    except ValueError as ve:
        return Response({"error": str(ve)}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response(
            {"error": "Failed to fetch loan data", "detail": str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


@api_view(["GET"])
# @permission_classes([IsAuthenticated])
def list_payments(request, loan_account_id):
    """
    List all payments for a loan account (paginated)

    GET /api/loans/<loan_account_id>/payments/
    ?page=1&page_size=10
    """
    payments = LoanEmiPayment.objects.filter(loan_account_id=loan_account_id).order_by("-payment_date")

    paginator = StandardResultsSetPagination()
    page = paginator.paginate_queryset(payments, request)

    serializer = LoanEmiPaymentSerializer(page, many=True)
    return paginator.get_paginated_response(serializer.data)


@api_view(["GET"])
# @permission_classes([IsAuthenticated])
def list_schedules(request, loan_account_id):
    """
    List all EMI schedules for a loan account (paginated)

    GET /api/loans/<loan_account_id>/schedules/
    ?status=PENDING&ordering=-due_date
    """
    queryset = LoanEmiSchedule.objects.filter(loan_account_id=loan_account_id)

    # Optional filters
    status = request.query_params.get("status")
    if status:
        queryset = queryset.filter(status=status.upper())

    ordering = request.query_params.get("ordering", "emi_no")
    queryset = queryset.order_by(ordering)

    paginator = StandardResultsSetPagination()
    page = paginator.paginate_queryset(queryset, request)

    serializer = LoanEmiScheduleSerializer(page, many=True)
    return paginator.get_paginated_response(serializer.data)