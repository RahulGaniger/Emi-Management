from kafka import KafkaProducer
import json
from .kafka_config import BOOTSTRAP_SERVERS


class KafkaEventProducer:
    def __init__(self):
        self.producer = KafkaProducer(
            bootstrap_servers=BOOTSTRAP_SERVERS,
            value_serializer=lambda v: json.dumps(v).encode('utf-8'),
            key_serializer=lambda k: str(k).encode('utf-8') if k else None,
        )
        print("✅ Kafka Producer initialized.")

    def send_event(self, topic, value, key=None):
        try:
            self.producer.send(topic, key=key, value=value)
            self.producer.flush()
        except Exception as e:
            print(f"❌ Failed to send event to Kafka topic '{topic}': {e}")