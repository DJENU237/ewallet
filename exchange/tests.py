from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.utils import timezone

from .models import Currency, ExchangeRate
from .services import (ExchangeError, convert_amount, get_active_currency,
                       get_latest_rate, round_amount)


class ExchangeServiceTests(TestCase):
    def setUp(self):
        self.before = timezone.now() - timedelta(days=1)
        self.xaf, _ = Currency.objects.get_or_create(
            code="XAF",
            defaults={"name": "Franc CFA", "decimal_places": 0, "is_active": True},
        )
        self.usd, _ = Currency.objects.get_or_create(
            code="USD",
            defaults={"name": "Dollar US", "decimal_places": 2, "is_active": True},
        )
        self.eur, _ = Currency.objects.get_or_create(
            code="EUR",
            defaults={"name": "Euro", "decimal_places": 2, "is_active": True},
        )

    def add_rate(self, a, b, rate, when=None):
        return ExchangeRate.objects.create(
            from_currency=a, to_currency=b, rate=Decimal(rate),
            effective_at=when or self.before)

    def test_active_currency_ok(self):
        self.assertEqual(get_active_currency("usd").code, "USD")

    def test_unsupported_currency(self):
        with self.assertRaises(ExchangeError):
            get_active_currency("GBP")

    def test_inactive_currency(self):
        self.eur.is_active = False
        self.eur.save()
        with self.assertRaises(ExchangeError):
            get_active_currency("EUR")

    def test_same_currency_rate_is_one(self):
        self.assertEqual(get_latest_rate("XAF", "XAF"), Decimal("1"))

    def test_direct_rate(self):
        self.add_rate(self.usd, self.xaf, "600")
        self.assertEqual(get_latest_rate("USD", "XAF"), Decimal("600"))

    def test_latest_rate_wins_and_history_kept(self):
        self.add_rate(self.usd, self.xaf, "600", self.before - timedelta(days=2))
        self.add_rate(self.usd, self.xaf, "610", self.before)
        self.assertEqual(get_latest_rate("USD", "XAF"), Decimal("610"))
        self.assertEqual(ExchangeRate.objects.count(), 2)

    def test_future_rate_ignored(self):
        self.add_rate(self.usd, self.xaf, "600")
        self.add_rate(self.usd, self.xaf, "700", timezone.now() + timedelta(days=1))
        self.assertEqual(get_latest_rate("USD", "XAF"), Decimal("600"))

    def test_missing_rate(self):
        with self.assertRaises(ExchangeError):
            get_latest_rate("USD", "EUR")

    def test_round_xaf_half_up(self):
        self.assertEqual(round_amount(Decimal("67.375"), self.xaf), Decimal("67"))
        self.assertEqual(round_amount(Decimal("0.5"), self.xaf), Decimal("1"))

    def test_round_usd_half_up(self):
        self.assertEqual(round_amount(Decimal("16.665"), self.usd), Decimal("16.67"))
        self.assertEqual(round_amount(Decimal("0.1667"), self.usd), Decimal("0.17"))

    def test_float_rejected(self):
        with self.assertRaises(ExchangeError):
            round_amount(16.67, self.usd)

    def test_official_example_inverse_pair(self):
        self.add_rate(self.usd, self.xaf, "600")
        amount, rate = convert_amount(Decimal("10000"), "XAF", "USD")
        self.assertEqual(amount, Decimal("16.67"))
        self.assertAlmostEqual(rate, Decimal(1) / Decimal(600), places=10)

    def test_direct_conversion(self):
        self.add_rate(self.usd, self.xaf, "600")
        amount, rate = convert_amount(Decimal("16.67"), "USD", "XAF")
        self.assertEqual(amount, Decimal("10002"))
        self.assertEqual(rate, Decimal("600"))

    def test_same_currency_conversion(self):
        amount, rate = convert_amount(Decimal("1234"), "XAF", "XAF")
        self.assertEqual((amount, rate), (Decimal("1234"), Decimal("1")))

    def test_invalid_amount(self):
        self.add_rate(self.usd, self.xaf, "600")
        with self.assertRaises(ExchangeError):
            convert_amount(Decimal("-1"), "XAF", "USD")
        with self.assertRaises(ExchangeError):
            convert_amount(10000.0, "XAF", "USD")