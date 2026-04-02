
from django.db import models
class EMIEventInbox(models.Model):
    event_id = models.CharField(max_length=100, primary_key=True)
    event_name = models.CharField(max_length=100)
    processed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "emi_event_inbox"
