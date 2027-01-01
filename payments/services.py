from django.db import transaction

from exchange.services import round_amount
from transfers.models import Transaction
from transfers.services import (
    HUNDRED,
    TransferError,
    _compute_breakdown,
    get_financial_config,
)
from users.models import UserProfile
from users.services import has_role, is_account_active
from wallets.models import Wallet
from wallets.services import WalletError, create_default_wallets, credit, debit


class PaymentError(Exception):
    pass


def _compute_merchant_breakdown(customer, merchant, raw_amount, from_code, to_code):
    if not is_account_active(merchant):
        raise PaymentError("Le compte commerçant n'est pas actif.")
    if not has_role(merchant, [UserProfile.Role.MERCHANT]):
        raise PaymentError("Le destinataire sélectionné n'est pas un commerçant.")

    try:
        data = _compute_breakdown(customer, merchant, raw_amount, from_code, to_code)
    except TransferError as exc:
        raise PaymentError(str(exc)) from exc

    config = get_financial_config()
    commission_raw = data["converted_amount"] * config.merchant_commission_percent / HUNDRED
    commission = round_amount(commission_raw, data["to_currency"])
    net_amount = round_amount(data["converted_amount"] - commission, data["to_currency"])

    data["commission_percent"] = config.merchant_commission_percent
    data["merchant_commission"] = commission
    data["merchant_net_amount"] = net_amount
    return data


def preview_merchant_payment(customer, merchant, raw_amount, from_code, to_code):
    return _compute_merchant_breakdown(customer, merchant, raw_amount, from_code, to_code)


@transaction.atomic
def execute_merchant_payment(customer, merchant, raw_amount, from_code, to_code):
    data = _compute_merchant_breakdown(customer, merchant, raw_amount, from_code, to_code)
    create_default_wallets(customer)
    create_default_wallets(merchant)

    customer_wallet = Wallet.objects.get(user=customer, currency=data["from_currency"])
    merchant_wallet = Wallet.objects.get(user=merchant, currency=data["to_currency"])

    try:
        debit(customer_wallet, data["total_debit"])
        credit(merchant_wallet, data["merchant_net_amount"])
    except WalletError as exc:
        raise PaymentError(str(exc)) from exc

    return Transaction.objects.create(
        sender=customer,
        receiver=merchant,
        from_currency=data["from_currency"],
        to_currency=data["to_currency"],
        transaction_type=Transaction.TransactionType.MERCHANT_PAYMENT,
        amount_sent=data["amount"],
        amount_received=data["merchant_net_amount"],
        proportional_fee=data["proportional_fee"],
        fixed_fee=data["fixed_fee"],
        tax_amount=data["tax_amount"],
        merchant_commission=data["merchant_commission"],
        total_debit=data["total_debit"],
        exchange_rate_used=data["rate_used"],
        status=Transaction.Status.COMPLETED,
    )