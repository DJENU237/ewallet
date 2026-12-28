from decimal import Decimal, ROUND_HALF_UP
from django.utils import timezone
from .models import Currency, ExchangeRate


class ExchangeError(Exception):
    """Erreur métier du moteur de change."""


def get_active_currency(code: str) -> Currency:
    if not isinstance(code, str) or not code.strip():
        raise ExchangeError("Le code de devise est manquant.")
    code = code.strip().upper()
    try:
        return Currency.objects.get(code=code, is_active=True)
    except Currency.DoesNotExist:
        raise ExchangeError(f"Devise non prise en charge : {code}.")


def _latest_rate_row(from_code, to_code):
    return (ExchangeRate.objects
            .filter(from_currency__code=from_code, to_currency__code=to_code,
                    effective_at__lte=timezone.now())
            .order_by("-effective_at", "-id").first())


def _resolve(from_code, to_code):
    """Retourne (taux_applique, taux_stocke, est_inverse)."""
    from_cur = get_active_currency(from_code)
    to_cur = get_active_currency(to_code)
    if from_cur.code == to_cur.code:
        return Decimal("1"), Decimal("1"), False
    direct = _latest_rate_row(from_cur.code, to_cur.code)
    if direct is not None:
        return direct.rate, direct.rate, False
    inverse = _latest_rate_row(to_cur.code, from_cur.code)
    if inverse is not None:
        return Decimal("1") / inverse.rate, inverse.rate, True
    raise ExchangeError(
        f"Aucun taux de change disponible pour {from_cur.code} -> {to_cur.code}.")


def get_latest_rate(from_code: str, to_code: str) -> Decimal:
    return _resolve(from_code, to_code)[0]


def round_amount(amount: Decimal, currency: Currency) -> Decimal:
    if not isinstance(amount, Decimal):
        raise ExchangeError("Le montant doit être un Decimal (float interdit).")
    quantum = Decimal(1).scaleb(-currency.decimal_places)
    return amount.quantize(quantum, rounding=ROUND_HALF_UP)


def convert_amount(amount: Decimal, from_code: str, to_code: str):
    if not isinstance(amount, Decimal):
        raise ExchangeError("Le montant doit être un Decimal (float interdit).")
    if not amount.is_finite() or amount < 0:
        raise ExchangeError("Le montant à convertir est invalide.")
    to_cur = get_active_currency(to_code)
    rate, stored, is_inverse = _resolve(from_code, to_code)
    raw = amount / stored if is_inverse else amount * rate
    return round_amount(raw, to_cur), rate