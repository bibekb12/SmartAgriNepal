from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.crops.models import Crop

from .models import Market, MarketPrice

User = get_user_model()


class MarketplaceAPITests(APITestCase):
    def setUp(self):
        self.farmer = User.objects.create_user(
            username="farmer",
            email="farmer@example.com",
            password="StrongPassword123!",
            role="farmer",
        )
        self.admin = User.objects.create_user(
            username="admin",
            email="admin@example.com",
            password="StrongPassword123!",
            role="admin",
            is_staff=True,
        )
        self.market = Market.objects.create(
            name="Kalimati",
            district="Kathmandu",
            address="Kalimati, Kathmandu",
        )
        self.crop = Crop.objects.create(name="Tomato")

    def test_non_admin_cannot_create_market_price_tc07(self):
        self.client.force_authenticate(user=self.farmer)
        res = self.client.post(
            reverse("market-price-list-create"),
            {
                "market": self.market.id,
                "crop": self.crop.id,
                "price_per_unit": "80.00",
                "unit": "kg",
            },
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_create_and_filter_market_prices(self):
        self.client.force_authenticate(user=self.admin)
        create_res = self.client.post(
            reverse("market-price-list-create"),
            {
                "market": self.market.id,
                "crop": self.crop.id,
                "price_per_unit": "80.00",
                "unit": "kg",
            },
            format="json",
        )
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(MarketPrice.objects.count(), 1)

        self.client.force_authenticate(user=None)
        list_res = self.client.get(
            reverse("market-price-list-create"),
            {"district": "Kathmandu", "q": "Tom"},
        )
        self.assertEqual(list_res.status_code, status.HTTP_200_OK)

    def test_admin_csv_import_upserts_prices(self):
        self.client.force_authenticate(user=self.admin)
        csv_content = (
            "market_name,district,crop_name,unit,price_per_unit\n"
            "Kalimati,Kathmandu,Tomato,kg,92.50\n"
        ).encode("utf-8")
        upload = SimpleUploadedFile("prices.csv", csv_content, content_type="text/csv")

        res = self.client.post(
            reverse("market-price-import"),
            {"file": upload},
            format="multipart",
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["created"], 1)
        price = MarketPrice.objects.get(market=self.market, crop=self.crop)
        self.assertEqual(price.price_per_unit, Decimal("92.50"))