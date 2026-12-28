from django.contrib import messages
from django.shortcuts import redirect, render

from users.permissions import active_account_required

from .forms import TransferForm
from .services import TransferError, create_quote, execute_transfer


@active_account_required
def transfer_quote_view(request):
    form = TransferForm(request.POST or None)
    quote = None
    if request.method == "POST" and form.is_valid():
        receiver = form.cleaned_data["receiver_username"]
        amount = form.cleaned_data["amount"]
        from_cur = form.cleaned_data["from_currency"].code
        to_cur = form.cleaned_data["to_currency"].code
        action = request.POST.get("action", "quote")

        try:
            if action == "confirm":
                tx = execute_transfer(request.user, receiver, amount, from_cur, to_cur)
                messages.success(
                    request,
                    f"Transfert effectué : {tx.amount_sent} {tx.from_currency.code} envoyés à {receiver.username}.",
                )
                return redirect("wallets:list")
            quote = create_quote(request.user, receiver, amount, from_cur, to_cur)
        except TransferError as exc:
            messages.error(request, str(exc))

    return render(request, "transfers/quote.html", {"form": form, "quote": quote})