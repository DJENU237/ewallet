from django.contrib import messages
from django.shortcuts import redirect, render

from users.permissions import active_account_required

from .forms import MerchantPaymentForm
from .services import PaymentError, execute_merchant_payment, preview_merchant_payment


@active_account_required
def merchant_payment_view(request):
    form = MerchantPaymentForm(request.POST or None)
    quote = None
    if request.method == "POST" and form.is_valid():
        merchant = form.cleaned_data["merchant"]
        amount = form.cleaned_data["amount"]
        from_cur = form.cleaned_data["from_currency"].code
        to_cur = form.cleaned_data["to_currency"].code
        action = request.POST.get("action", "preview")

        try:
            if action == "confirm":
                tx = execute_merchant_payment(request.user, merchant, amount, from_cur, to_cur)
                messages.success(
                    request,
                    (
                        f"Paiement effectué : {tx.amount_sent} {tx.from_currency.code} "
                        f"(net commerçant : {tx.amount_received} {tx.to_currency.code})."
                    ),
                )
                return redirect("reports:history")
            quote = preview_merchant_payment(request.user, merchant, amount, from_cur, to_cur)
            quote["merchant"] = merchant
        except PaymentError as exc:
            messages.error(request, str(exc))

    return render(request, "payments/pay.html", {"form": form, "quote": quote})