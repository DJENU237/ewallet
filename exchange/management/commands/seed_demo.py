from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from exchange.models import Currency, ExchangeRate
from transfers.models import FinancialConfig


class Command(BaseCommand):
    help = "Initialise les devises, taux de change et configuration financière par défaut."

    def handle(self, *args, **options):
        xaf, _ = Currency.objects.get_or_create(
            code="XAF",
            defaults={"name": "Franc CFA", "decimal_places": 0, "is_active": True},
        )
        usd, _ = Currency.objects.get_or_create(
            code="USD",
            defaults={"name": "Dollar US", "decimal_places": 2, "is_active": True},
        )
        eur, _ = Currency.objects.get_or_create(
            code="EUR",
            defaults={"name": "Euro", "decimal_places": 2, "is_active": True},
        )
        now = timezone.now()
        ExchangeRate.objects.get_or_create(
            from_currency=usd,
            to_currency=xaf,
            defaults={"rate": Decimal("600.000000"), "effective_at": now},
        )
        ExchangeRate.objects.get_or_create(
            from_currency=eur,
            to_currency=xaf,
            defaults={"rate": Decimal("655.000000"), "effective_at": now},
        )
        FinancialConfig.objects.get_or_create(is_active=True)
        self.stdout.write(self.style.SUCCESS("Données de démo initialisées (XAF, USD, EUR + taux + config)."))