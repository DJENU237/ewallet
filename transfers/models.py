from decimal import Decimal

from django.conf import settings
from django.db import models


class FinancialConfig(models.Model):
    fee_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("2.50"),
    )
    fixed_fee_xaf = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("100.00"),
    )
    tax_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("19.25"),
    )
    merchant_commission_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("1.00"),
    )
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return (
            f"Frais {self.fee_percent}% + {self.fixed_fee_xaf} XAF | "
            f"Taxe {self.tax_percent}% | Commission {self.merchant_commission_percent}%"
        )


class TransferQuote(models.Model):
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="sent_quotes",
    )
    receiver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="quotes_received",
    )
    from_currency = models.ForeignKey(
        "exchange.Currency",
        on_delete=models.PROTECT,
        related_name="quotes_from",
    )
    to_currency = models.ForeignKey(
        "exchange.Currency",
        on_delete=models.PROTECT,
        related_name="quotes_to",
    )
    amount_to_send = models.DecimalField(max_digits=18, decimal_places=2)
    converted_amount = models.DecimalField(max_digits=18, decimal_places=2)
    proportional_fee = models.DecimalField(max_digits=18, decimal_places=2)
    fixed_fee = models.DecimalField(max_digits=18, decimal_places=2)
    tax_amount = models.DecimalField(max_digits=18, decimal_places=2)
    total_debit = models.DecimalField(max_digits=18, decimal_places=2)
    rate_used = models.DecimalField(max_digits=18, decimal_places=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Devis {self.amount_to_send} {self.from_currency.code} -> {self.converted_amount} {self.to_currency.code}"


class Transaction(models.Model):
    class TransactionType(models.TextChoices):
        P2P = "P2P", "Transfert P2P"
        MERCHANT_PAYMENT = "MERCHANT_PAYMENT", "Paiement commerçant"

    class Status(models.TextChoices):
        COMPLETED = "COMPLETED", "Effectué"
        FAILED = "FAILED", "Échoué"

    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="sent_transactions",
    )
    receiver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="received_transactions",
    )
    from_currency = models.ForeignKey(
        "exchange.Currency",
        on_delete=models.PROTECT,
        related_name="transactions_from",
    )
    to_currency = models.ForeignKey(
        "exchange.Currency",
        on_delete=models.PROTECT,
        related_name="transactions_to",
    )
    transaction_type = models.CharField(
        max_length=20,
        choices=TransactionType.choices,
        default=TransactionType.P2P,
    )
    amount_sent = models.DecimalField(max_digits=18, decimal_places=2)
    amount_received = models.DecimalField(max_digits=18, decimal_places=2)
    proportional_fee = models.DecimalField(
        max_digits=18,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    fixed_fee = models.DecimalField(
        max_digits=18,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    tax_amount = models.DecimalField(
        max_digits=18,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    merchant_commission = models.DecimalField(
        max_digits=18,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    total_debit = models.DecimalField(
        max_digits=18,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    exchange_rate_used = models.DecimalField(max_digits=18, decimal_places=6)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.COMPLETED,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender} -> {self.receiver}: {self.amount_sent} {self.from_currency.code}"