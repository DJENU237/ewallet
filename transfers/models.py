from decimal import Decimal
from django.conf import settings
from django.db import models

class FinancialConfig(models.Model):
    fee_percent = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("1.00"))
    fee_min = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0.00"))
    fee_max = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("5000.00"))
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Frais {self.fee_percent}% - min {self.fee_min} / max {self.fee_max}"

    class Transaction(models.Model):
        sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sent_transactions")
        receiver = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="received_transactions")
        from_currency = models.ForeignKey("exchange.Currency", on_delete=models.PROTECT, related_name="transactions_from")
        to_currency = models.ForeignKey("exchange.Currency", on_delete=models.PROTECT, related_name="transactions_to")
        amount_sent = models.DecimalField(max_digits=18, decimal_places=2)
        amount_received = models.DecimalField(max_digits=18, decimal_places=2)
        fee_amount = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0.00"))
        exchange_rate_used = models.DecimalField(max_digits=18, decimal_places=6)
        status = models.CharField(max_length=20, default="COMPLETED")
        created_at = models.DateTimeField(auto_now_add=True)

        def __str__(self):
            return f"{self.sender} -> {self.receiver} : {self.amount_sent} {self.from_currency.code}"

    class TransferQuote(models.Model):
         sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    receiver = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="quotes_received")
    from_currency = models.ForeignKey("exchange.Currency", on_delete=models.PROTECT, related_name="quotes_from")
    to_currency = models.ForeignKey("exchange.Currency", on_delete=models.PROTECT, related_name="quotes_to")   
    amount_to_send = models.DecimalField(max_digits=18, decimal_places=2)
    estimated_fee = models.DecimalField(max_digits=18, decimal_places=2)
    estimated_received = models.DecimalField(max_digits=18, decimal_places=2)
    rate_used = models.DecimalField(max_digits=18, decimal_places=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Devis {self.amount_to_send} {self.from_currency.code} -> {self.estimated_received} {self.to_currency.code}"