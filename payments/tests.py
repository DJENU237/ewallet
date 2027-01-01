from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.utils import timezone

from exchange.models import Currency, ExchangeRate
from transfers.models import Transaction
from users.models import UserProfile
from users.services import create_user_with_profile
from wallets.models import Wallet
from wallets.services import credit

from .services import PaymentError, execute_merchant_payment, preview_merchant_payment


class PaymentsSprint3Tests(TestCase):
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
        self.customer, _ = create_user_with_profile(
            username="client_p3",
            email="client_p3@test.cm",
            password="Password123!",
            full_name="Client P3",
            role=UserProfile.Role.CUSTOMER,
        )
        self.merchant, _ = create_user_with_profile(
            username="shop_p3",
            email="shop_p3@test.cm",
            password="Password123!",
            full_name="Boutique P3",
            role=UserProfile.Role.MERCHANT,
        )
        self.other_customer, _ = create_user_with_profile(
            username="autre_p3",
            email="autre_p3@test.cm",
            password="Password123!",
            full_name="Autre Client",
            role=UserProfile.Role.CUSTOMER,
        )
        credit(Wallet.objects.get(user=self.customer, currency=self.xaf), Decimal("20000"))

    def test_official_tp_merchant_payment_example(self):
        quote = preview_merchant_payment(
            self.customer, self.merchant, Decimal("10000"), "XAF", "USD"
        )
        self.assertEqual(quote["converted_amount"], Decimal("16.67"))
        self.assertEqual(quote["merchant_commission"], Decimal("0.17"))
        self.assertEqual(quote["merchant_net_amount"], Decimal("16.50"))
        self.assertEqual(quote["total_debit"], Decimal("10417"))

        tx = execute_merchant_payment(
            self.customer, self.merchant, Decimal("10000"), "XAF", "USD"
        )
        self.assertEqual(tx.transaction_type, Transaction.TransactionType.MERCHANT_PAYMENT)
        self.assertEqual(
            Wallet.objects.get(user=self.customer, currency=self.xaf).balance,
            Decimal("9583"),
        )
        self.assertEqual(
            Wallet.objects.get(user=self.merchant, currency=self.usd).balance,
            Decimal("16.50"),
        )

    def test_reject_non_merchant_recipient(self):
        with self.assertRaises(PaymentError):
            execute_merchant_payment(
                self.customer, self.other_customer, Decimal("1000"), "XAF", "USD"
            )
        self.assertEqual(Transaction.objects.count(), 0)