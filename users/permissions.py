from functools import wraps

from django.contrib import messages
from django.contrib.auth import logout
from django.shortcuts import redirect

from .services import has_role, is_account_active


def active_account_required(view_func):
  @wraps(view_func)
  def _wrapped(request, *args, **kwargs):
    if not request.user.is_authenticated:
      return redirect("users:login")
    if not is_account_active(request.user):
      logout(request)
      messages.error(request, "Votre compte est bloqué ou inactif.")
      return redirect("users:login")
    return view_func(request, *args, **kwargs)

  return _wrapped


def role_required(*allowed_roles):
  def decorator(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
      if not request.user.is_authenticated:
        return redirect("users:login")
      if not is_account_active(request.user):
        logout(request)
        messages.error(request, "Votre compte est bloqué ou inactif.")
        return redirect("users:login")
      if not has_role(request.user, allowed_roles):
        messages.error(request, "Accès refusé pour votre rôle.")
        return redirect("users:dashboard")
      return view_func(request, *args, **kwargs)

    return _wrapped

  return decorator