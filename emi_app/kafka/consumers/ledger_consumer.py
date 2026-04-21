from kafka import KafkaConsumer
from decimal import Decimal
from django.db import transaction, IntegrityError, close_old_connections
import logging
from django.conf import settings
from django.utils import timezone

from ..kafka_utils.kafka_config import (
    BOOTSTRAP_SERVERS,
    CONSUMER_SETTINGS,
    TOPICS,
)

from ...services.emi_payment import make_payment
from ...models import EMIEventInbox  # 🔥 you MUST create this

logger = logging.getLogger(__name__)


class LoanRepaymentLedgerPostedConsumer:

    def __init__(self):

        self.consumer = KafkaConsumer(
            TOPICS["loan-repayment-ledger-posted"],
            bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
            group_id="loan-repayment-ledger-posted-group",
            enable_auto_commit=False,
            **CONSUMER_SETTINGS,
        )

    def start(self):

        logger.info("🟢 LoanRepaymentLedgerPostedConsumer started")

        for message in self.consumer:

            close_old_connections()

            payload = message.value
            topic = message.topic

            logger.info(f"📩 Received from {topic}: {payload}")

            try:

                # 🔥 STEP 1: Validate event
                if payload.get("status") != "SUCCESS":
                    logger.warning("⏭ Skipping non-success transaction")
                    self.consumer.commit()
                    continue

                event_id = f"{payload.get('event')}-{payload.get('transaction_id')}"

                metadata = payload.get("metadata", {})
                totals = payload.get("totals", {})

                loan_account_id = metadata.get("loan_account_id")
                emi_number = metadata.get("emi_number")
                total_amount = Decimal(totals.get("total_amount", "0"))

                if not loan_account_id or not emi_number:
                    raise ValueError("Invalid event: missing required fields")

                if total_amount <= 0:
                    raise ValueError("Invalid amount")

                event_id = payload.get("transaction_id")

                with transaction.atomic():

                    EMIEventInbox.objects.create(
                        event_id=event_id,
                        event_name="loan-repayment-posted"
                    )

                    service_data = {
                        "loan_account_id": loan_account_id,
                        "emi_number": emi_number,
                        "amount_paid": total_amount,
                        "payment_mode": "UPI",
                        "reference_id": event_id,
                        "payment_date": timezone.now(),
                    }

                    result = make_payment(service_data)

                # 🔥 STEP 5: Commit Kafka offset ONLY AFTER SUCCESS
                self.consumer.commit()

            except IntegrityError:
                # 🔥 Duplicate event (idempotency hit)
                logger.warning(f"⚠ Duplicate event ignored: {event_id}")
                self.consumer.commit()

            except Exception as e:
                logger.exception("❌ Processing failed — Kafka will retry")
                # ❌ DO NOT commit → Kafka retry