from django.contrib import messages
from django.contrib.auth import login, logout
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import LoginForm, RegisterForm
from .models import UserProfile
from .permissions import active_account_required, role_required
from .services import get_user_profile, toggle_user_status
from reports.services import get_transaction_history
from wallets.services import create_default_wallets, get_formatted_wallets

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
    create_default_wallets(request.user)
    wallets = get_formatted_wallets(request.user)
    recent_count = get_transaction_history(request.user).count()
    return render(
        request,
        "users/dashboard.html",
        {
            "profile": profile,
            "wallets": wallets,
            "recent_count": recent_count,
        },
    )

@role_required(UserProfile.Role.ADMIN)
def admin_space_view(request):
  profiles = UserProfile.objects.select_related("user").order_by("-created_at")
  return render(request, "users/admin_space.html", {"profiles": profiles})

@require_POST
@role_required(UserProfile.Role.ADMIN)
def toggle_user_status_view(request, profile_id):
    profile = get_object_or_404(UserProfile.objects.select_related("user"), pk=profile_id)
    if profile.user == request.user or profile.user.is_superuser:
        messages.error(request, "Impossible de suspendre ce compte administrateur.")
        return redirect("users:admin_space")
    updated = toggle_user_status(profile)
    action = "suspendu" if updated.status == UserProfile.Status.SUSPENDED else "réactivé"
    messages.success(request, f"Le compte {updated.user.username} a été {action}.")
    return redirect("users:admin_space")