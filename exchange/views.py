from decimal import Decimal, InvalidOperation
from django.shortcuts import render
from .models import ExchangeRate

def convert_view(request):
    result = None
    amount = request.GET.get("amount")
    from_currency = request.GET.get("from_currency", "USD")
    to_currency = request.GET.get("to_currency", "XAF")

    if amount:
        try:
            amount = Decimal(amount)
            rate = ExchangeRate.objects.filter(
                from_currency__code=from_currency,
                to_currency__code=to_currency
            ).first()

            if rate:
                result = rate.convert(amount)
            else:
                result = None

        except (InvalidOperation, ValueError):
            amount = None

    return render(request, "exchange/convert.html", {
        "result": result,
        "amount": amount,
        "from_currency": from_currency,
        "to_currency": to_currency,
    })