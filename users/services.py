from django.contrib.auth.models import User
from django.db import transaction

from .models import UserProfile


def create_user_with_profile(
    *,
    username,
    email,
    password,
    full_name,
    role=UserProfile.Role.CUSTOMER,
    status=UserProfile.Status.ACTIVE,
):
  with transaction.atomic():
    user = User.objects.create_user(
        username=username,
        email=email,
        password=password,
    )
    profile = UserProfile.objects.create(
        user=user,
        full_name=full_name,
        role=role,
        status=status,
    )
  return user, profile


def get_user_profile(user):
  if not user or not user.is_authenticated:
    return None
  return UserProfile.objects.filter(user=user).first()


def is_account_active(user):
  profile = get_user_profile(user)
  if user.is_superuser:
    return True
  return profile is not None and profile.status == UserProfile.Status.ACTIVE


def has_role(user, allowed_roles):
  if not user or not user.is_authenticated:
    return False
  if user.is_superuser and UserProfile.Role.ADMIN in allowed_roles:
    return True
  profile = get_user_profile(user)
  return profile is not None and profile.role in allowed_roles

def toggle_user_status(profile):
    if profile.status == UserProfile.Status.ACTIVE:
        profile.status = UserProfile.Status.SUSPENDED
    else:
        profile.status = UserProfile.Status.ACTIVE
    profile.save(update_fields=["status"])
    return profile