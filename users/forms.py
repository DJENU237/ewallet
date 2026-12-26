from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError

from .models import UserProfile
from .services import create_user_with_profile, is_account_active


class RegisterForm(forms.Form):
  username = forms.CharField(max_length=150, label="Nom d'utilisateur")
  full_name = forms.CharField(max_length=150, label="Nom complet")
  email = forms.EmailField(label="Adresse e-mail")
  role = forms.ChoiceField(
      choices=[
          (UserProfile.Role.CUSTOMER, "Client"),
          (UserProfile.Role.MERCHANT, "Commerçant"),
      ],
      label="Type de compte",
  )
  password1 = forms.CharField(
      widget=forms.PasswordInput,
      min_length=8,
      label="Mot de passe",
  )
  password2 = forms.CharField(
      widget=forms.PasswordInput,
      label="Confirmer le mot de passe",
  )

  def clean_username(self):
    username = self.cleaned_data["username"].strip()
    if User.objects.filter(username=username).exists():
      raise ValidationError("Ce nom d'utilisateur est déjà utilisé.")
    return username

  def clean_email(self):
    email = self.cleaned_data["email"].strip().lower()
    if User.objects.filter(email__iexact=email).exists():
      raise ValidationError("Cette adresse e-mail est déjà utilisée.")
    return email

  def clean(self):
    cleaned_data = super().clean()
    p1 = cleaned_data.get("password1")
    p2 = cleaned_data.get("password2")
    if p1 and p2 and p1 != p2:
      raise ValidationError("Les mots de passe ne correspondent pas.")
    return cleaned_data

  def save(self):
    return create_user_with_profile(
        username=self.cleaned_data["username"],
        email=self.cleaned_data["email"],
        password=self.cleaned_data["password1"],
        full_name=self.cleaned_data["full_name"],
        role=self.cleaned_data["role"],
    )


class LoginForm(AuthenticationForm):
  username = forms.CharField(label="Nom d'utilisateur")
  password = forms.CharField(widget=forms.PasswordInput, label="Mot de passe")

  def confirm_login_allowed(self, user):
    super().confirm_login_allowed(user)
    if not is_account_active(user):
      raise ValidationError(
          "Votre compte est bloqué. Contactez l'administrateur.",
          code="suspended",
      )