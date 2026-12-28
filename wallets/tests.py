from decimal import Decimal

from django.contrib.auth.models import User
from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse

from exchange.models import Currency
from users.models import UserProfile
from users.services import create_user_with_profile

from .models import Wallet
from .services import WalletError, create_default_wallets, credit, debit


class WalletsSprint2Tests(TestCase):
    def setUp(self):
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
        self.user, _ = create_user_with_profile(
            username="alice",
            email="alice@test.cm",
            password="Password123!",
            full_name="Alice Test",
            role=UserProfile.Role.CUSTOMER,
        )

    def test_auto_created_three_wallets(self):
        wallets = Wallet.objects.filter(user=self.user)
        self.assertEqual(wallets.count(), 3)
        codes = set(wallets.values_list("currency__code", flat=True))
        self.assertEqual(codes, {"XAF", "USD", "EUR"})
        for w in wallets:
            self.assertEqual(w.balance, Decimal("0.00"))

    def test_unique_wallet_per_currency(self):
        with self.assertRaises(IntegrityError):
            Wallet.objects.create(user=self.user, currency=self.xaf, balance=Decimal("0"))

    def test_credit_and_debit(self):
        wallet = Wallet.objects.get(user=self.user, currency=self.xaf)
        wallet = credit(wallet, Decimal("1000"))
        self.assertEqual(wallet.balance, Decimal("1000"))
        wallet = debit(wallet, Decimal("400"))
        self.assertEqual(wallet.balance, Decimal("600"))

    def test_debit_insufficient_or_invalid(self):
        wallet = Wallet.objects.get(user=self.user, currency=self.xaf)
        with self.assertRaises(WalletError):
            debit(wallet, Decimal("100"))
        with self.assertRaises(WalletError):
            debit(wallet, Decimal("0"))
        with self.assertRaises(WalletError):
            credit(wallet, Decimal("-50"))

    def test_negative_balance_constraint(self):
        wallet = Wallet.objects.get(user=self.user, currency=self.xaf)
        wallet.balance = Decimal("-1")
        with self.assertRaises(IntegrityError):
            wallet.save()

    def test_wallet_list_view(self):
        self.client.login(username="alice", password="Password123!")
        response = self.client.get(reverse("wallets:list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "XAF")
        self.assertContains(response, "USD")
        self.assertContains(response, "EUR")