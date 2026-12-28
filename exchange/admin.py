from django.contrib import admin
from .models import Currency, ExchangeRate

@admin.register(Currency)
class CurrencyAdmin(admin.ModelAdmin):
    list_display = ["code", "name", "decimal_places", "is_active"]
    list_filter = ["is_active"]
    search_fields = ["code", "name"]

@admin.register(ExchangeRate)
class ExchangeRateAdmin(admin.ModelAdmin):
    list_display = ["from_currency", "to_currency", "rate", "effective_at"]
    list_filter = ["from_currency", "to_currency"]
    search_fields = ["from_currency__code", "to_currency__code"]