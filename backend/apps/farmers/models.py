from django.conf import settings
from django.db import models

from common.validators import validate_positive_decimal, validate_soil_ph


def validate_positive_area(value):
    validate_positive_decimal(value, "Area")


class Farm(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="farms",
    )
    name = models.CharField(max_length=150)
    district = models.CharField(max_length=100, db_index=True)
    municipality = models.CharField(max_length=120, blank=True)
    area_hectares = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[validate_positive_area],
    )
    soil_type = models.CharField(max_length=60, blank=True)
    soil_ph = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[validate_soil_ph],
    )
    irrigation = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["owner", "name", "district"],
                name="unique_owner_farm_name_district",
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.district})"