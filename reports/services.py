from decimal import Decimal

from django.db.models import Q, Sum

from transfers.models import Transaction
from users.models import UserProfile
from users.services import has_role


def get_transaction_history(user, tx_type="", direction=""):
    qs = Transaction.objects.select_related(
        "sender", "receiver", "from_currency", "to_currency"
    ).order_by("-created_at")

    if not (user.is_superuser or has_role(user, [UserProfile.Role.ADMIN])):
        qs = qs.filter(Q(sender=user) | Q(receiver=user))

    if tx_type in {
        Transaction.TransactionType.P2P,
        Transaction.TransactionType.MERCHANT_PAYMENT,
    }:
        qs = qs.filter(transaction_type=tx_type)

    if direction == "sent":
        qs = qs.filter(sender=user)
    elif direction == "received":
        qs = qs.filter(receiver=user)

    return qs


def get_summary_stats(queryset):
    agg = queryset.aggregate(
        total_prop_fee=Sum("proportional_fee"),
        total_fixed_fee=Sum("fixed_fee"),
        total_tax=Sum("tax_amount"),
        total_commission=Sum("merchant_commission"),
    )
    prop_fee = agg["total_prop_fee"] or Decimal("0.00")
    fixed_fee = agg["total_fixed_fee"] or Decimal("0.00")
    return {
        "count": queryset.count(),
        "total_fees": prop_fee + fixed_fee,
        "total_tax": agg["total_tax"] or Decimal("0.00"),
        "total_commission": agg["total_commission"] or Decimal("0.00"),
    }