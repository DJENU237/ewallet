from django import forms
from django.contrib.auth import get_user_model

from exchange.models import Currency
from users.models import UserProfile

User = get_user_model()


class MerchantPaymentForm(forms.Form):
    merchant = forms.ModelChoiceField(
        queryset=User.objects.none(),
        label="Commerçant",
    )
    amount = forms.DecimalField(
        max_digits=18,
        decimal_places=2,
        label="Montant à payer",
    )
    from_currency = forms.ModelChoiceField(
        queryset=Currency.objects.filter(is_active=True),
        to_field_name="code",
        label="Devise débitée",
    )
    to_currency = forms.ModelChoiceField(
        queryset=Currency.objects.filter(is_active=True),
        to_field_name="code",
        label="Devise du commerçant",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["merchant"].queryset = (
            User.objects.filter(
                profile__role=UserProfile.Role.MERCHANT,
                profile__status=UserProfile.Status.ACTIVE,
            )
            .select_related("profile")
            .order_by("username")
        )
        self.fields["merchant"].label_from_instance = (
            lambda u: f"{u.profile.full_name} ({u.username})"
        )

    def clean_amount(self):
        amount = self.cleaned_data.get("amount")
        if amount is None or amount <= 0:
            raise forms.ValidationError("Le montant doit être strictement positif.")
        return amount