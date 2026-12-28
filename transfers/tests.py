from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.utils import timezone

from exchange.models import Currency, ExchangeRate
from users.models import UserProfile
from users.services import create_user_with_profile
from wallets.models import Wallet
from wallets.services import credit

from .models import Transaction
from .services import TransferError, create_quote, execute_transfer


class TransfersSprint2Tests(TestCase):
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
            username="alice",
            email="alice@test.cm",
            password="Password123!",
            full_name="Alice",
            role=UserProfile.Role.CUSTOMER,
        )
        self.bob, _ = create_user_with_profile(
            username="bob",
            email="bob@test.cm",
            password="Password123!",
            full_name="Bob",
            role=UserProfile.Role.CUSTOMER,
        )
        alice_xaf = Wallet.objects.get(user=self.alice, currency=self.xaf)
        credit(alice_xaf, Decimal("20000"))

    def test_official_tp_quote_example(self):
        quote = create_quote(self.alice, self.bob, Decimal("10000"), "XAF", "USD")
        self.assertEqual(quote.converted_amount, Decimal("16.67"))
        self.assertEqual(quote.proportional_fee, Decimal("250"))
        self.assertEqual(quote.fixed_fee, Decimal("100"))
        self.assertEqual(quote.tax_amount, Decimal("67"))
        self.assertEqual(quote.total_debit, Decimal("10417"))

    def test_execute_transfer_atomic_updates_both_wallets(self):
        tx = execute_transfer(self.alice, self.bob, Decimal("10000"), "XAF", "USD")
        alice_xaf = Wallet.objects.get(user=self.alice, currency=self.xaf)
        bob_usd = Wallet.objects.get(user=self.bob, currency=self.usd)
        self.assertEqual(alice_xaf.balance, Decimal("9583"))
        self.assertEqual(bob_usd.balance, Decimal("16.67"))
        self.assertEqual(tx.status, Transaction.Status.COMPLETED)

    def test_reject_self_transfer(self):
        with self.assertRaises(TransferError):
            execute_transfer(self.alice, self.alice, Decimal("1000"), "XAF", "XAF")

    def test_reject_insufficient_balance_and_rollback(self):
        with self.assertRaises(TransferError):
            execute_transfer(self.alice, self.bob, Decimal("25000"), "XAF", "USD")
        alice_xaf = Wallet.objects.get(user=self.alice, currency=self.xaf)
        bob_usd = Wallet.objects.get(user=self.bob, currency=self.usd)
        self.assertEqual(alice_xaf.balance, Decimal("20000"))
        self.assertEqual(bob_usd.balance, Decimal("0.00"))
        self.assertEqual(Transaction.objects.count(), 0)