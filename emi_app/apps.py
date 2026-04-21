from django.apps import AppConfig
import os



class EmiConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'emi_app'

    
    def ready(self):
        if os.environ.get("KAFKA_ENABLED")=="1":
            from .kafka_event import run_kafka
            run_kafka()