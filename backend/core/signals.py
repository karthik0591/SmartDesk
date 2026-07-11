from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Ticket
from .tasks import classify_ticket_task

@receiver(post_save, sender=Ticket)
def trigger_ticket_classification(sender, instance, created, **kwargs):
    if created:
        classify_ticket_task.delay(instance.id)
