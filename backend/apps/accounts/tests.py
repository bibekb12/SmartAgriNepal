from django.test import TestCase

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class AccountsAPITests(APITestCase):
    def test_register_farmer_hashes_password_and_creates_profile(self):
        url = reverse("accounts-register")
        payload = {
            "email": "ram@example.com",
            "username": "ram_farmer",
            "password": "StrongPassword123!",
            "role": "farmer",
            "full_name": "Ram Bahadur",
            "district": "Lalitpur",
        }
        res = self.client.post(url, payload, format="json")
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)

        user = User.objects.get(email="ram@example.com")
        self.assertNotEqual(user.password, "StrongPassword123!")
        self.assertTrue(user.check_password("StrongPassword123!"))
        self.assertTrue(hasattr(user, "farmer_profile"))
        self.assertFalse(user.is_verified_expert)

    def test_cannot_register_as_admin(self):
        url = reverse("accounts-register")
        payload = {
            "email": "hacker@example.com",
            "username": "hacker",
            "password": "StrongPassword123!",
            "role": "admin",
        }
        res = self.client.post(url, payload, format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_returns_jwt_tokens(self):
        user = User.objects.create_user(
            username="sita",
            email="sita@example.com",
            password="StrongPassword123!",
            role="farmer",
        )
        url = reverse("accounts-login")
        res = self.client.post(
            url,
            {"email": user.email, "password": "StrongPassword123!"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("access", res.data)
        self.assertIn("refresh", res.data)

    def test_non_admin_cannot_list_users_or_verify_expert(self):
        farmer = User.objects.create_user(
            username="farmer1",
            email="farmer1@example.com",
            password="StrongPassword123!",
            role="farmer",
        )
        expert = User.objects.create_user(
            username="expert1",
            email="expert1@example.com",
            password="StrongPassword123!",
            role="expert",
        )
        self.client.force_authenticate(user=farmer)

        list_res = self.client.get(reverse("accounts-admin-users"))
        self.assertEqual(list_res.status_code, status.HTTP_403_FORBIDDEN)

        verify_res = self.client.patch(
            reverse("accounts-admin-verify-expert", kwargs={"pk": expert.pk}),
            {"is_verified_expert": True},
            format="json",
        )
        self.assertEqual(verify_res.status_code, status.HTTP_403_FORBIDDEN)