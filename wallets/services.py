from decimal import Decimal

from django.db import transaction

from exchange.models import Currency
from exchange.services import round_amount

from .models import Wallet


class WalletError(Exception):
    pass


def _validate_amount(amount):
    if not isinstance(amount, Decimal) or not amount.is_finite() or amount <= 0:
        raise WalletError("Le montant doit être un Decimal strictement positif.")


def create_default_wallets(user):
    currencies = Currency.objects.filter(
        code__in=["XAF", "USD", "EUR"],
        is_active=True,
    )
    wallets = []
    for currency in currencies:
        wallet, _ = Wallet.objects.get_or_create(
            user=user,
            currency=currency,
            defaults={"balance": Decimal("0.00")},
        )
        wallets.append(wallet)
    return wallets


def get_user_wallets(user):
    return (
        Wallet.objects.filter(user=user)
        .select_related("currency")
        .order_by("currency__code")
    )


def get_formatted_wallets(user):
    items = []
    for wallet in get_user_wallets(user):
        items.append(
            {
                "wallet": wallet,
                "currency": wallet.currency,
                "display_balance": round_amount(wallet.balance, wallet.currency),
            }
        )
    return items


@transaction.atomic
def credit(wallet, amount):
    _validate_amount(amount)
    locked = Wallet.objects.select_for_update().select_related("currency").get(pk=wallet.pk)
    locked.balance = round_amount(locked.balance + amount, locked.currency)
    locked.save(update_fields=["balance", "updated_at"])
    return locked


@transaction.atomic
def debit(wallet, amount):
    _validate_amount(amount)
    locked = Wallet.objects.select_for_update().select_related("currency").get(pk=wallet.pk)
    if locked.balance < amount:
        raise WalletError("Solde insuffisant.")
    locked.balance = round_amount(locked.balance - amount, locked.currency)
    locked.save(update_fields=["balance", "updated_at"])
    return locked