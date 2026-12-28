from django import forms
from django.contrib.auth import get_user_model

from exchange.models import Currency

User = get_user_model()


class TransferForm(forms.Form):
    receiver_username = forms.CharField(max_length=150, label="Destinataire (username)")
    amount = forms.DecimalField(max_digits=18, decimal_places=2, label="Montant à envoyer")
    from_currency = forms.ModelChoiceField(
        queryset=Currency.objects.filter(is_active=True),
        to_field_name="code",
        label="Devise source",
    )
    to_currency = forms.ModelChoiceField(
        queryset=Currency.objects.filter(is_active=True),
        to_field_name="code",
        label="Devise reçue",
    )

    def clean_receiver_username(self):
        username = self.cleaned_data["receiver_username"].strip()
        try:
            return User.objects.get(username=username)
        except User.DoesNotExist:
            raise forms.ValidationError("Utilisateur destinataire introuvable.") from None

    def clean_amount(self):
        amount = self.cleaned_data.get("amount")
        if amount is None or amount <= 0:
            raise forms.ValidationError("Le montant doit être strictement positif.")
        return amount