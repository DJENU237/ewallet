from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm


User = get_user_model()


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Email")
    
    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]
        
        
    def clean_email(self):
        email = self.cleaned_data["email"]
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Un compte avec cet email existe deja.")
        return email
        
        
class LoginForm(AuthenticationForm):
     username = forms.CharField(label="Nom d'utilisateur")
     password = forms.CharField(label="Mot de passe", widget=forms.PasswordInput)                
