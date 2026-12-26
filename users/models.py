from django.conf import settings
from django.db import models


class UserProfile(models.Model):
  class Role(models.TextChoices):
    CUSTOMER = "CUSTOMER", "Client"
    MERCHANT = "MERCHANT", "Commerçant"
    ADMIN = "ADMIN", "Administrateur"

  class Status(models.TextChoices):
    ACTIVE = "ACTIVE", "Actif"
    SUSPENDED = "SUSPENDED", "Bloqué"

  user = models.OneToOneField(
      settings.AUTH_USER_MODEL,
      on_delete=models.CASCADE,
      related_name="profile",
  )
  full_name = models.CharField(max_length=150)
  role = models.CharField(
      max_length=20,
      choices=Role.choices,
      default=Role.CUSTOMER,
  )
  status = models.CharField(
      max_length=20,
      choices=Status.choices,
      default=Status.ACTIVE,
  )
  created_at = models.DateTimeField(auto_now_add=True)

  def __str__(self):
    return f"{self.full_name} ({self.get_role_display()})"