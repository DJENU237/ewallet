from django.contrib import admin

from .models import FinancialConfig, Transaction, TransferQuote


@admin.register(FinancialConfig)
class FinancialConfigAdmin(admin.ModelAdmin):
    list_display = (
        "fee_percent",
        "fixed_fee_xaf",
        "tax_percent",
        "merchant_commission_percent",
        "is_active",
    )


@admin.register(TransferQuote)
class TransferQuoteAdmin(admin.ModelAdmin):
    list_display = (
        "sender",
        "receiver",
        "amount_to_send",
        "from_currency",
        "converted_amount",
        "to_currency",
        "total_debit",
        "created_at",
    )


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = (
        "sender",
        "receiver",
        "transaction_type",
        "amount_sent",
        "from_currency",
        "amount_received",
        "to_currency",
        "total_debit",
        "status",
        "created_at",
    )
    list_filter = ("transaction_type", "status", "from_currency", "to_currency")