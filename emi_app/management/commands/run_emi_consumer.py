# # balance_management_app/management/commands/run_balance_consumer.py
# from django.core.management.base import BaseCommand
# from balance_management_app.consumers.balance_consumer import BalanceConsumer

# class Command(BaseCommand):
#     help = "Run Kafka consumer for balance management service"
#     from balance_management_app.consumers.balance_consumer import BalanceConsumer
#     def handle(self, *args, **kwargs):
#         consumer = BalanceConsumer()
#         consumer.start()
import threading
from django.core.management.base import BaseCommand
from ...kafka.consumers.ledger_consumer import LoanRepaymentLedgerPostedConsumer
# from balance_management_app.consumers.transaction_success_consumer import TransactionSuccessConsumer

class Command(BaseCommand):
    help = "Start all Kafka consumers concurrently (for dev or testing)."

    def handle(self, *args, **options):
        consumers = [
            LoanRepaymentLedgerPostedConsumer()
        ]

        threads = []
        for consumer in consumers:
            t = threading.Thread(target=consumer.start, daemon=True)
            t.start()
            threads.append(t)
            self.stdout.write(self.style.SUCCESS(f"Started {consumer.__class__.__name__}"))

        self.stdout.write(self.style.SUCCESS("✅ All consumers are running. Press Ctrl+C to stop."))

        # Keep alive
        try:
            for t in threads:
                t.join()
        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING("🛑 Shutting down consumers..."))
def run():
    from django.core.management import call_command
    call_command("run_emi_consumer")