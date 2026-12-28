from django.contrib.auth import get_user_model
from django.db.models.signals import post_save
from django.dispatch import receiver

from .services import create_default_wallets

User = get_user_model()


@receiver(post_save, sender=User)
def create_wallets_for_new_user(sender, instance, created, **kwargs):
    if created:
        create_default_wallets(instance)