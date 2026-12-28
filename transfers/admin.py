from django.contrib import admin
from .models import FinancialConfig, Transaction, TransferQuote

@admin.register(FinancialConfig)
class FinancialConfigAdmin(admin.ModelAdmin):
    list_display = ('id', 'fee_percent', 'fee_min', 'fee_max', 'is_active')
    list_filter = ('is_active',)

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('id', 'sender', 'receiver', 'from_currency', 'to_currency', 'amount_sent', 'amount_received', 'status', 'created_at')
    list_filter = ('status', 'from_currency', 'to_currency')
    search_fields = ('sender__username', 'receiver__username')
    readonly_fields = ('created_at',)

@admin.register(TransferQuote)
class TransferQuoteAdmin(admin.ModelAdmin):
    list_display = ('id', 'sender', 'receiver', 'from_currency', 'to_currency', 'amount_to_send', 'estimated_received')
    list_filter = ('from_currency', 'to_currency')