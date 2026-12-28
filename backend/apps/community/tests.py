from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import ExpertProfile
from apps.crops.models import Crop
from apps.notifications.models import Notification

from .models import ConsultationAnswer, ConsultationQuery

User = get_user_model()


class CommunityAPITests(APITestCase):
    def setUp(self):
        self.farmer_a = User.objects.create_user(
            username="farmer_a",
            email="farmer_a@example.com",
            password="StrongPassword123!",
            role="farmer",
        )
        self.farmer_b = User.objects.create_user(
            username="farmer_b",
            email="farmer_b@example.com",
            password="StrongPassword123!",
            role="farmer",
        )
        self.unverified_expert = User.objects.create_user(
            username="expert_pending",
            email="pending@example.com",
            password="StrongPassword123!",
            role="expert",
            is_verified_expert=False,
        )
        self.verified_expert = User.objects.create_user(
            username="expert_verified",
            email="dr.sharma@example.com",
            password="StrongPassword123!",
            role="expert",
            is_verified_expert=True,
        )
        ExpertProfile.objects.create(
            user=self.verified_expert,
            full_name="Dr. Sharma",
            specialization="Plant Pathology",
        )
        self.admin = User.objects.create_user(
            username="admin",
            email="admin@example.com",
            password="StrongPassword123!",
            role="admin",
            is_staff=True,
        )
        self.crop = Crop.objects.create(name="Tomato")
        self.query = ConsultationQuery.objects.create(
            farmer=self.farmer_a,
            crop=self.crop,
            title="Leaf curl on seedlings",
            description="Young tomato leaves are curling after heavy rain.",
            district="Kavre",
        )

    def test_unauthenticated_user_cannot_access_queries(self):
        res = self.client.get(reverse("consultation-query-list-create"))
        self.assertIn(res.status_code, (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN))

    def test_farmer_can_create_and_filter_queries(self):
        self.client.force_authenticate(user=self.farmer_a)
        payload = {
            "title": "Soil drainage issue",
            "description": "Water stays in the plot for two days.",
            "district": "Lalitpur",
            "crop": self.crop.id,
        }
        create_res = self.client.post(
            reverse("consultation-query-list-create"),
            payload,
            format="json",
        )
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(create_res.data["status"], ConsultationQuery.Status.OPEN)

        mine_res = self.client.get(
            reverse("consultation-query-list-create"),
            {"mine": "true", "district": "Lalitpur"},
        )
        self.assertEqual(mine_res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(mine_res.data["results"]), 1)

    def test_farmer_cannot_answer_query(self):
        self.client.force_authenticate(user=self.farmer_b)
        res = self.client.post(
            reverse("consultation-answer-create", kwargs={"pk": self.query.pk}),
            {"body": "Try applying compost and checking drainage."},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(ConsultationAnswer.objects.count(), 0)

    def test_unverified_expert_cannot_answer_query(self):
        self.client.force_authenticate(user=self.unverified_expert)
        res = self.client.post(
            reverse("consultation-answer-create", kwargs={"pk": self.query.pk}),
            {"body": "Unverified agronomic advice."},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(ConsultationAnswer.objects.count(), 0)

    def test_verified_expert_answer_updates_status_and_creates_notification(self):
        self.client.force_authenticate(user=self.verified_expert)
        res = self.client.post(
            reverse("consultation-answer-create", kwargs={"pk": self.query.pk}),
            {"body": "Improve drainage trenches and monitor for whiteflies."},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["expert_name"], "Dr. Sharma")
        self.assertTrue(res.data["expert_verified"])

        self.query.refresh_from_db()
        self.assertEqual(self.query.status, ConsultationQuery.Status.ANSWERED)

        notif = Notification.objects.filter(user=self.farmer_a).first()
        self.assertIsNotNone(notif)
        self.assertEqual(notif.kind, Notification.Kind.CONSULTATION_REPLY)
        self.assertIn(self.query.title, notif.message)
        self.assertEqual(notif.target_url, f"/consultations/{self.query.pk}")

    def test_only_owner_or_admin_can_patch_or_delete_query(self):
        url = reverse("consultation-query-detail", kwargs={"pk": self.query.pk})

        # Another farmer cannot close or delete
        self.client.force_authenticate(user=self.farmer_b)
        patch_res = self.client.patch(url, {"status": "closed"}, format="json")
        self.assertEqual(patch_res.status_code, status.HTTP_403_FORBIDDEN)
        del_res = self.client.delete(url)
        self.assertEqual(del_res.status_code, status.HTTP_403_FORBIDDEN)

        # Owner can close
        self.client.force_authenticate(user=self.farmer_a)
        owner_patch = self.client.patch(url, {"status": "closed"}, format="json")
        self.assertEqual(owner_patch.status_code, status.HTTP_200_OK)
        self.assertEqual(owner_patch.data["status"], ConsultationQuery.Status.CLOSED)

        # Admin can delete
        self.client.force_authenticate(user=self.admin)
        admin_del = self.client.delete(url)
        self.assertEqual(admin_del.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(ConsultationQuery.objects.filter(pk=self.query.pk).exists())

    def test_disallowed_methods_return_405(self):
        self.client.force_authenticate(user=self.farmer_a)
        res = self.client.put(reverse("consultation-query-list-create"), {}, format="json")
        self.assertEqual(res.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)