from django.conf import settings
from django.db import models
from django.utils.text import slugify

from common.validators import validate_ph_range, validate_positive_decimal, validate_soil_ph


class Crop(models.Model):
    class Season(models.TextChoices):
        SPRING = "spring", "Spring"
        MONSOON = "monsoon", "Monsoon"
        AUTUMN = "autumn", "Autumn"
        WINTER = "winter", "Winter"
        YEAR_ROUND = "year_round", "Year-Round"

    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    category = models.CharField(max_length=80, blank=True)
    season = models.CharField(max_length=20, choices=Season.choices, default=Season.YEAR_ROUND)
    description = models.TextField(blank=True)
    cultivation_guide = models.TextField(blank=True)
    harvest_days = models.PositiveIntegerField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class CropRequirement(models.Model):
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name="requirements")
    soil_type = models.CharField(max_length=60, db_index=True)
    min_ph = models.DecimalField(max_digits=4, decimal_places=2, validators=[validate_soil_ph])
    max_ph = models.DecimalField(max_digits=4, decimal_places=2, validators=[validate_soil_ph])
    irrigation_req = models.BooleanField(default=False)
    season = models.CharField(max_length=20, choices=Crop.Season.choices, blank=True)
    weight = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default="1.00",
        validators=[validate_positive_decimal],
    )

    class Meta:
        ordering = ["crop__name", "soil_type"]

    def clean(self):
        validate_ph_range(self.min_ph, self.max_ph)

    def __str__(self):
        return f"{self.crop.name} ({self.soil_type}, pH {self.min_ph}-{self.max_ph})"
    
    def validate_positive_weight(value):
        validate_positive_decimal(value, "Weight")

class CropRecommendation(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="crop_recommendations",
    )
    farm_id = models.PositiveIntegerField(null=True, blank=True)
    soil_type = models.CharField(max_length=60)
    soil_ph = models.DecimalField(max_digits=4, decimal_places=2, validators=[validate_soil_ph])
    season = models.CharField(max_length=20, choices=Crop.Season.choices)
    irrigation = models.BooleanField(default=False)
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name="recommendations")
    match_score = models.DecimalField(max_digits=5, decimal_places=2)
    reason = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-match_score"]

    def __str__(self):
        return f"{self.crop.name} ({self.match_score}%) for user {self.user_id}"

