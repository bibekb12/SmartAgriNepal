# apps/accounts/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models
from common.validators import validate_nepal_phone


class User(AbstractUser):
    class Role(models.TextChoices):
        FARMER = "farmer", "Farmer"
        EXPERT = "expert", "Agricultural Expert"
        BUYER = "buyer", "Buyer"
        SELLER = "seller", "Seller"
        ADMIN = "admin", "Administrator"

    email = models.EmailField(unique=True)
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.FARMER,
    )
    is_email_verified = models.BooleanField(default=False)
    is_verified_expert = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    def __str__(self):
        return self.email


class FarmerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="farmer_profile")
    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20, blank=True, validators=[validate_nepal_phone])
    district = models.CharField(max_length=100, blank=True)
    default_weather_location = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f"{self.full_name} ({self.user.email})"


class ExpertProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="expert_profile")
    full_name = models.CharField(max_length=150)
    specialization = models.CharField(max_length=150)
    bio = models.TextField(blank=True)
    phone = models.CharField(max_length=20, blank=True, validators=[validate_nepal_phone])

    def __str__(self):
        return f"{self.full_name} - {self.specialization}"