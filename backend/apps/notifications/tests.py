from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Notification

User = get_user_model()


class NotificationAPITests(APITestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(
            username="farmer_a",
            email="a@example.com",
            password="StrongPassword123!",
            role="farmer",
        )
        self.user_b = User.objects.create_user(
            username="farmer_b",
            email="b@example.com",
            password="StrongPassword123!",
            role="farmer",
        )
        self.notif_a = Notification.objects.create(
            user=self.user_a,
            title="Reply",
            message="Expert answered your query.",
            target_url="/consultations/1",
        )
        self.notif_b = Notification.objects.create(
            user=self.user_b,
            title="Other",
            message="Private notification.",
        )

    def test_list_returns_only_owned_notifications_and_unread_count(self):
        self.client.force_authenticate(user=self.user_a)
        res = self.client.get(reverse("notification-list"))
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["unread_count"], 1)
        self.assertEqual(len(res.data["results"]), 1)

    def test_cannot_mark_another_users_notification_read(self):
        self.client.force_authenticate(user=self.user_a)
        res = self.client.patch(
            reverse("notification-mark-read", kwargs={"pk": self.notif_b.pk}),
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_mark_single_and_all_read(self):
        Notification.objects.create(user=self.user_a, message="Second alert")
        self.client.force_authenticate(user=self.user_a)

        one_res = self.client.patch(
            reverse("notification-mark-read", kwargs={"pk": self.notif_a.pk}),
            format="json",
        )
        self.assertEqual(one_res.status_code, status.HTTP_200_OK)
        self.assertTrue(one_res.data["is_read"])

        all_res = self.client.post(reverse("notification-mark-all-read"), format="json")
        self.assertEqual(all_res.status_code, status.HTTP_200_OK)
        self.assertEqual(all_res.data["unread_count"], 0)