from datetime import timedelta
from decimal import Decimal
from unittest.mock import patch

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from .models import WeatherRecord
from .services import WeatherUpstreamError


class WeatherAPITests(APITestCase):
    def test_requires_location_param(self):
        res = self.client.get(reverse("weather-proxy"))
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_returns_fresh_cached_record_without_external_call(self):
        record = WeatherRecord.objects.create(
            location="Lalitpur",
            normalized_location="lalitpur",
            temp_c=Decimal("22.50"),
            humidity=70,
            rainfall_mm=Decimal("0.00"),
            condition="Clear",
            fetched_at=timezone.now() - timedelta(minutes=5),
        )
        with patch("apps.weather.services._fetch_openweather_payload") as mocked_fetch:
            res = self.client.get(reverse("weather-proxy"), {"location": "Lalitpur"})
            mocked_fetch.assert_not_called()

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertFalse(res.data["stale"])
        self.assertEqual(res.data["source"], "cache")
        self.assertEqual(res.data["data"]["id"], record.id)

    def test_falls_back_to_stale_cache_on_upstream_failure_tc06(self):
        stale_record = WeatherRecord.objects.create(
            location="Lalitpur",
            normalized_location="lalitpur",
            temp_c=Decimal("19.00"),
            humidity=82,
            rainfall_mm=Decimal("6.50"),
            condition="Rain",
            fetched_at=timezone.now() - timedelta(hours=3),
        )
        with (
            patch("config.settings.OPENWEATHER_API_KEY", "test-key", create=True),
            patch(
                "apps.weather.services._fetch_openweather_payload",
                side_effect=WeatherUpstreamError("timeout"),
            ),
        ):
            res = self.client.get(reverse("weather-proxy"), {"location": "Lalitpur"})

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertTrue(res.data["stale"])
        self.assertEqual(res.data["source"], "stale_cache")
        self.assertEqual(res.data["data"]["id"], stale_record.id)