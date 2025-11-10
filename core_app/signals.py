from django.db.models.signals import pre_save
from django.dispatch import receiver
from .models import Gallery

@receiver(pre_save, sender=Gallery)
def ensure_single_current_gallery(sender, instance, **kwargs):
    if instance.current:
        sender.objects.exclude(pk=instance.pk).update(current=False)