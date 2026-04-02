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
    def send_event(self, topic, event_data):
        try:
            # print(f"📤 Publishing event → topic: '{topic}' → data: {event_data}")
            self.producer.send(topic, value=event_data)
            self.producer.flush()
        except Exception as e:
            print(f"❌ Failed to send event to Kafka topic '{topic}': {e}")