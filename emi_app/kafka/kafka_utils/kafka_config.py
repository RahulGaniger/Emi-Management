# ledger_app/utils/kafka_config.py

import json
from django.conf import settings
# Kafka bootstrap servers
BOOTSTRAP_SERVERS =settings.KAFKA_BOOTSTRAP_SERVERS

# Kafka topic names
TOPICS = {
  
    "loan-repayment-ledger-posted": "loan-repayment-ledger-posted",
    "foreclosure-status-changed": "foreclosure-status-changed",
   
    }

# Optional: consumer settings defaults
CONSUMER_SETTINGS = {
    'auto_offset_reset': 'earliest',   # start from beginning if no offset       # auto commit offsets
    'value_deserializer': lambda v: json.loads(v.decode('utf-8')),  # decode JSON
    'key_deserializer': lambda k: k.decode('utf-8') if k else None
}

# Optional: producer settings defaults
PRODUCER_SETTINGS = {
    'key_serializer': lambda k: k.encode('utf-8') if k else None,
    'value_serializer': lambda v: json.dumps(v).encode('utf-8')
}
