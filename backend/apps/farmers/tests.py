from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Farm

User = get_user_model()


class FarmAPITests(APITestCase):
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
        self.farm_a = Farm.objects.create(
            owner=self.farmer_a,
            name="Khumaltar Plot A",
            district="Lalitpur",
            area_hectares=Decimal("1.25"),
            soil_type="Loam",
            soil_ph=Decimal("6.50"),
            irrigation=True,
        )

    def test_owner_sees_only_own_farms(self):
        self.client.force_authenticate(user=self.farmer_b)
        res = self.client.get(reverse("farm-list-create"))
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data["results"]), 0)

    def test_create_patch_and_delete_farm(self):
        self.client.force_authenticate(user=self.farmer_a)
        create_res = self.client.post(
            reverse("farm-list-create"),
            {
                "name": "Godawari Terrace",
                "district": "Lalitpur",
                "area_hectares": "0.75",
                "soil_type": "Clay Loam",
                "soil_ph": "6.2",
                "irrigation": False,
            },
            format="json",
        )
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        farm_id = create_res.data["id"]

        patch_res = self.client.patch(
            reverse("farm-detail", kwargs={"pk": farm_id}),
            {"irrigation": True},
            format="json",
        )
        self.assertEqual(patch_res.status_code, status.HTTP_200_OK)
        self.assertTrue(patch_res.data["irrigation"])

        del_res = self.client.delete(reverse("farm-detail", kwargs={"pk": farm_id}))
        self.assertEqual(del_res.status_code, status.HTTP_204_NO_CONTENT)

    def test_cannot_access_another_farmers_farm_detail(self):
        self.client.force_authenticate(user=self.farmer_b)
        res = self.client.get(reverse("farm-detail", kwargs={"pk": self.farm_a.pk}))
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)