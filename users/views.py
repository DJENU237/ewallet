from django.contrib import messages
from django.contrib.auth import login, logout
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .forms import LoginForm, RegisterForm
from .models import UserProfile
from .permissions import active_account_required, role_required
from .services import get_user_profile


def register_view(request):
  if request.user.is_authenticated:
    return redirect("users:dashboard")
  form = RegisterForm(request.POST or None)
  if request.method == "POST" and form.is_valid():
    user, _ = form.save()
    login(request, user)
    messages.success(request, "Compte créé avec succès.")
    return redirect("users:dashboard")
  return render(request, "users/register.html", {"form": form})


def login_view(request):
  if request.user.is_authenticated:
    return redirect("users:dashboard")
  form = LoginForm(request, data=request.POST or None)
  if request.method == "POST" and form.is_valid():
    login(request, form.get_user())
    return redirect("users:dashboard")
  return render(request, "users/login.html", {"form": form})


@require_POST
def logout_view(request):
  logout(request)
  messages.info(request, "Vous êtes déconnecté.")
  return redirect("users:login")


@active_account_required
def dashboard_view(request):
  profile = get_user_profile(request.user)
  return render(request, "users/dashboard.html", {"profile": profile})


@role_required(UserProfile.Role.ADMIN)
def admin_space_view(request):
  profiles = UserProfile.objects.select_related("user").order_by("-created_at")
  return render(request, "users/admin_space.html", {"profiles": profiles})