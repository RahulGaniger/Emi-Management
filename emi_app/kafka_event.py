import threading
import logging
log = logging.getLogger(__name__)

def run_kafka():
    from .management.commands.run_emi_consumer import run

    thread = threading.Thread(target=run, daemon=True)
    thread.start()
    log.info("Kafka emi consumer started")
    print("Kafka emi consumer started")