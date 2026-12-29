from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from .forms import RegisterForm, LoginForm


def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Compte creer avec succes.")
        return redirect("dashboard")
    return render(request, "users/register.html", {"form": form})
    
    
def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = LoginForm(request, data = request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        if getattr(user, "status", None) == "BLOCKED":
            messages.error(request, "Votre compte est bloque.")
            return render(request, "users/login.html", {"form":form})
            
            
def logout_view(request):
    logout(request)
    messages.success(request, "Vous etes deconnecte.")
    return redirect("login")
    
@login_required(login_url="login")
def dashboard_view(request):
    return render(request, "users/dashboard.html", {"user": request.user})    
