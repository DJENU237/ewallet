from django.shortcuts import render

from users.permissions import active_account_required

from .services import create_default_wallets, get_formatted_wallets


@active_account_required
def wallet_list_view(request):
    create_default_wallets(request.user)
    items = get_formatted_wallets(request.user)
    return render(request, "wallets/list.html", {"items": items})