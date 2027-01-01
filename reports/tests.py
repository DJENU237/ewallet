from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from exchange.models import Currency, ExchangeRate
from payments.services import execute_merchant_payment
from transfers.services import execute_transfer
from users.models import UserProfile
from users.services import create_user_with_profile
from wallets.models import Wallet
from wallets.services import credit

from .services import get_summary_stats, get_transaction_history


class ReportsSprint3Tests(TestCase):
    def setUp(self):
        self.xaf, _ = Currency.objects.get_or_create(
            code="XAF",
            defaults={"name": "Franc CFA", "decimal_places": 0, "is_active": True},
        )
        self.usd, _ = Currency.objects.get_or_create(
            code="USD",
            defaults={"name": "Dollar US", "decimal_places": 2, "is_active": True},
        )
        ExchangeRate.objects.create(
            from_currency=self.usd,
            to_currency=self.xaf,
            rate=Decimal("600"),
            effective_at=timezone.now() - timedelta(days=1),
        )
        self.alice, _ = create_user_with_profile(
            username="alice_r",
            email="alice_r@test.cm",
            password="Password123!",
            full_name="Alice",
            role=UserProfile.Role.CUSTOMER,
        )
        self.shop, _ = create_user_with_profile(
            username="shop_r",
            email="shop_r@test.cm",
            password="Password123!",
            full_name="Shop",
            role=UserProfile.Role.MERCHANT,
        )
        credit(Wallet.objects.get(user=self.alice, currency=self.xaf), Decimal("50000"))
        execute_transfer(self.alice, self.shop, Decimal("1000"), "XAF", "XAF")
        execute_merchant_payment(self.alice, self.shop, Decimal("10000"), "XAF", "USD")

    def test_history_filter_and_stats(self):
        all_tx = get_transaction_history(self.alice)
        self.assertEqual(all_tx.count(), 2)
        merchant_only = get_transaction_history(self.alice, tx_type="MERCHANT_PAYMENT")
        self.assertEqual(merchant_only.count(), 1)
        stats = get_summary_stats(merchant_only)
        self.assertEqual(stats["total_commission"], Decimal("0.17"))

    def test_history_page_renders(self):
        self.client.login(username="alice_r", password="Password123!")
        response = self.client.get(reverse("reports:history"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Paiement commerçant")