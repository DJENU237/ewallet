from django.test import TestCase
from django.urls import reverse

from .models import UserProfile
from .services import create_user_with_profile


class UsersSprint1Tests(TestCase):
  def setUp(self):
    self.customer, _ = create_user_with_profile(
        username="client1",
        email="client1@test.cm",
        password="Password123!",
        full_name="Client Test",
        role=UserProfile.Role.CUSTOMER,
    )
    self.admin, _ = create_user_with_profile(
        username="admin1",
        email="admin1@test.cm",
        password="Password123!",
        full_name="Admin Test",
        role=UserProfile.Role.ADMIN,
    )
    self.blocked, _ = create_user_with_profile(
        username="blocked1",
        email="blocked1@test.cm",
        password="Password123!",
        full_name="Compte Bloqué",
        role=UserProfile.Role.CUSTOMER,
        status=UserProfile.Status.SUSPENDED,
    )

  def test_register_creates_user_and_profile(self):
    response = self.client.post(
        reverse("users:register"),
        {
            "username": "nouveau",
            "full_name": "Nouveau Client",
            "email": "nouveau@test.cm",
            "role": UserProfile.Role.CUSTOMER,
            "password1": "Password123!",
            "password2": "Password123!",
        },
    )
    self.assertRedirects(response, reverse("users:dashboard"))
    self.assertTrue(UserProfile.objects.filter(full_name="Nouveau Client").exists())

  def test_suspended_user_cannot_login(self):
    response = self.client.post(
        reverse("users:login"),
        {"username": "blocked1", "password": "Password123!"},
    )
    self.assertEqual(response.status_code, 200)
    self.assertContains(response, "bloqué")

  def test_customer_denied_admin_space(self):
    self.client.login(username="client1", password="Password123!")
    response = self.client.get(reverse("users:admin_space"))
    self.assertRedirects(response, reverse("users:dashboard"))

  def test_admin_allowed_admin_space(self):
    self.client.login(username="admin1", password="Password123!")
    response = self.client.get(reverse("users:admin_space"))
    self.assertEqual(response.status_code, 200)
    self.assertContains(response, "Client Test")