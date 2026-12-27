from decimal import Decimal

from django.conf import settings
from django.db import models

from common.validators import validate_positive_decimal


class Market(models.Model):
    name = models.CharField(max_length=150)
    district = models.CharField(max_length=100, db_index=True)
    address = models.CharField(max_length=255, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["district", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["name", "district"],
                name="unique_market_name_district",
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.district})"


class MarketPrice(models.Model):
    class Unit(models.TextChoices):
        KG = "kg", "Per kg"
        QUINTAL = "quintal", "Per quintal"
        DOZEN = "dozen", "Per dozen"

    market = models.ForeignKey(
        Market,
        on_delete=models.CASCADE,
        related_name="prices",
    )
    crop = models.ForeignKey(
        "crops.Crop",
        on_delete=models.CASCADE,
        related_name="market_prices",
    )
    price_per_unit = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[validate_positive_decimal],
    )
    unit = models.CharField(
        max_length=20,
        choices=Unit.choices,
        default=Unit.KG,
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="market_price_updates",
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at", "market__name"]
        indexes = [
            models.Index(fields=["crop", "market", "updated_at"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["market", "crop", "unit"],
                name="unique_market_crop_unit_price",
            )
        ]

    def __str__(self):
        return f"{self.crop} @ {self.market}: Rs. {self.price_per_unit}/{self.unit}"