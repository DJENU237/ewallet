from django.shortcuts import render

from users.permissions import active_account_required

from .services import get_summary_stats, get_transaction_history


@active_account_required
def history_view(request):
    tx_type = request.GET.get("type", "")
    direction = request.GET.get("direction", "")
    transactions = get_transaction_history(request.user, tx_type=tx_type, direction=direction)
    stats = get_summary_stats(transactions)
    return render(
        request,
        "reports/history.html",
        {
            "transactions": transactions,
            "stats": stats,
            "tx_type": tx_type,
            "direction": direction,
        },
    )