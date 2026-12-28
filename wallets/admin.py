from django.contrib import admin

from .models import Wallet


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ("user", "currency", "balance", "updated_at")
    list_filter = ("currency",)
    search_fields = ("user__username",)