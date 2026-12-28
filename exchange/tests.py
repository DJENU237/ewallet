from decimal import Decimal

from django.db import IntegrityError, transaction
from django.test import TestCase

from .models import Currency, ExchangeRate


class CurrencyModelTests(TestCase):

    def test_create_currency(self):
        currency = Currency.objects.create(
            code="CAD",
            name="Dollar canadien",
            decimal_places=2,
        )

        self.assertEqual(currency.code, "CAD")
        self.assertTrue(currency.is_active)

    def test_currency_code_is_unique(self):
        Currency.objects.create(
            code="GBP",
            name="Livre sterling",
            decimal_places=2,
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Currency.objects.create(
                    code="GBP",
                    name="Livre en double",
                    decimal_places=2,
                )


class ExchangeRateModelTests(TestCase):

    def test_create_exchange_rate(self):
        xaf = Currency.objects.get(code="XAF")
        eur = Currency.objects.get(code="EUR")

        rate = ExchangeRate.objects.create(
            from_currency=xaf,
            to_currency=eur,
            rate=Decimal("655.957000"),
            effective_at="2026-12-28T10:00:00Z",
        )

        self.assertEqual(rate.rate, Decimal("655.957000"))
        self.assertEqual(rate.from_currency.code, "XAF")
        self.assertEqual(rate.to_currency.code, "EUR")
