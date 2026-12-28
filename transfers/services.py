from decimal import Decimal, InvalidOperation

from django.contrib.auth import get_user_model
from django.db import transaction

from exchange.services import (
    ExchangeError,
    convert_amount,
    get_active_currency,
    round_amount,
)
from users.services import is_account_active
from wallets.models import Wallet
from wallets.services import WalletError, create_default_wallets, credit, debit

from .models import FinancialConfig, Transaction, TransferQuote

User = get_user_model()
HUNDRED = Decimal("100")


class TransferError(Exception):
    pass


def get_financial_config():
    config = FinancialConfig.objects.filter(is_active=True).order_by("-id").first()
    if config is None:
        config = FinancialConfig.objects.create()
    return config


def _parse_amount(raw_amount):
    if isinstance(raw_amount, float):
        raise TransferError("Montant invalide.")
    try:
        amount = raw_amount if isinstance(raw_amount, Decimal) else Decimal(str(raw_amount))
    except (InvalidOperation, ValueError, TypeError):
        raise TransferError("Le montant doit être numérique.") from None
    if not amount.is_finite() or amount <= 0:
        raise TransferError("Le montant doit être strictement positif.")
    return amount


def _compute_breakdown(sender, receiver, raw_amount, from_code, to_code):
    amount = _parse_amount(raw_amount)
    if sender == receiver:
        raise TransferError("Auto-transfert interdit.")
    if not is_account_active(sender):
        raise TransferError("Votre compte est bloqué ou inactif.")
    if not is_account_active(receiver):
        raise TransferError("Le destinataire n'est pas actif.")

    try:
        from_currency = get_active_currency(from_code)
        to_currency = get_active_currency(to_code)
        converted_amount, rate = convert_amount(amount, from_currency.code, to_currency.code)
    except ExchangeError as exc:
        raise TransferError(str(exc)) from exc

    config = get_financial_config()
    proportional_raw = amount * config.fee_percent / HUNDRED

    if from_currency.code == "XAF":
        fixed_raw = config.fixed_fee_xaf
    else:
        try:
            fixed_raw, _ = convert_amount(config.fixed_fee_xaf, "XAF", from_currency.code)
        except ExchangeError as exc:
            raise TransferError(str(exc)) from exc

    total_fees_raw = proportional_raw + fixed_raw
    tax_raw = total_fees_raw * config.tax_percent / HUNDRED
    total_debit_raw = amount + total_fees_raw + tax_raw

    return {
        "amount": round_amount(amount, from_currency),
        "from_currency": from_currency,
        "to_currency": to_currency,
        "converted_amount": converted_amount,
        "proportional_fee": round_amount(proportional_raw, from_currency),
        "fixed_fee": round_amount(fixed_raw, from_currency),
        "tax_amount": round_amount(tax_raw, from_currency),
        "total_debit": round_amount(total_debit_raw, from_currency),
        "rate_used": rate,
    }


def create_quote(sender, receiver, raw_amount, from_code, to_code):
    data = _compute_breakdown(sender, receiver, raw_amount, from_code, to_code)
    return TransferQuote.objects.create(
        sender=sender,
        receiver=receiver,
        from_currency=data["from_currency"],
        to_currency=data["to_currency"],
        amount_to_send=data["amount"],
        converted_amount=data["converted_amount"],
        proportional_fee=data["proportional_fee"],
        fixed_fee=data["fixed_fee"],
        tax_amount=data["tax_amount"],
        total_debit=data["total_debit"],
        rate_used=data["rate_used"],
    )


@transaction.atomic
def execute_transfer(sender, receiver, raw_amount, from_code, to_code):
    data = _compute_breakdown(sender, receiver, raw_amount, from_code, to_code)
    create_default_wallets(sender)
    create_default_wallets(receiver)

    sender_wallet = Wallet.objects.get(user=sender, currency=data["from_currency"])
    receiver_wallet = Wallet.objects.get(user=receiver, currency=data["to_currency"])

    try:
        debit(sender_wallet, data["total_debit"])
        credit(receiver_wallet, data["converted_amount"])
    except WalletError as exc:
        raise TransferError(str(exc)) from exc

    return Transaction.objects.create(
        sender=sender,
        receiver=receiver,
        from_currency=data["from_currency"],
        to_currency=data["to_currency"],
        transaction_type=Transaction.TransactionType.P2P,
        amount_sent=data["amount"],
        amount_received=data["converted_amount"],
        proportional_fee=data["proportional_fee"],
        fixed_fee=data["fixed_fee"],
        tax_amount=data["tax_amount"],
        total_debit=data["total_debit"],
        exchange_rate_used=data["rate_used"],
        status=Transaction.Status.COMPLETED,
    )