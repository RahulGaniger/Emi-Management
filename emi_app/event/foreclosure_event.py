from django.utils import timezone
from ..kafka.kafka_utils.kafka_producer import producer
from ..kafka.kafka_utils.kafka_config import TOPICS


def publish_foreclosure_event(foreclosure, payment_reference=None):
    event = {
        "event": "FORECLOSURE_STATUS_CHANGED",
        "loan_account_id": foreclosure.loan_account_id,
        "status": foreclosure.status,
        "total_amount": str(foreclosure.total_payable),
        "payment_reference": payment_reference,
        "timestamp": timezone.now().isoformat()
    }

    producer.send_event(
        topic=TOPICS["foreclosure-status-changed"],
        key=foreclosure.loan_account_id,   # ✅ partition key
        value=event
    )