from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import ExpertProfile, FarmerProfile

User = get_user_model()


class FarmerProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = FarmerProfile
        fields = ["full_name", "phone", "district", "default_weather_location"]


class ExpertProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExpertProfile
        fields = ["full_name", "specialization", "bio", "phone"]


class UserSerializer(serializers.ModelSerializer):
    farmer_profile = FarmerProfileSerializer(read_only=True)
    expert_profile = ExpertProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "username",
            "role",
            "is_email_verified",
            "is_verified_expert",
            "created_at",
            "farmer_profile",
            "expert_profile",
        ]
        read_only_fields = ["id", "is_email_verified", "is_verified_expert", "created_at"]


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    full_name = serializers.CharField(write_only=True, required=False, default="")
    phone = serializers.CharField(write_only=True, required=False, default="")
    district = serializers.CharField(write_only=True, required=False, default="")
    specialization = serializers.CharField(write_only=True, required=False, default="")

    class Meta:
        model = User
        fields = [
            "email",
            "username",
            "password",
            "role",
            "full_name",
            "phone",
            "district",
            "specialization",
        ]

    def validate_role(self, value):
        # Prevent public self-registration as admin
        if value == User.Role.ADMIN:
            raise serializers.ValidationError("Cannot register as administrator.")
        return value

    @transaction.atomic
    def create(self, validated_data):
        full_name = validated_data.pop("full_name", "")
        phone = validated_data.pop("phone", "")
        district = validated_data.pop("district", "")
        specialization = validated_data.pop("specialization", "")
        password = validated_data.pop("password")

        user = User(**validated_data)
        user.set_password(password)
        user.is_verified_expert = False
        user.save()

        if user.role == User.Role.FARMER:
            FarmerProfile.objects.create(
                user=user,
                full_name=full_name or user.username,
                phone=phone,
                district=district,
                default_weather_location=district,
            )
        elif user.role == User.Role.EXPERT:
            ExpertProfile.objects.create(
                user=user,
                full_name=full_name or user.username,
                specialization=specialization or "General Agronomy",
                phone=phone,
            )
        return user


class EmailTokenObtainPairSerializer(TokenObtainPairSerializer):
    username_field = User.EMAIL_FIELD


class AdminExpertVerifySerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "email", "role", "is_verified_expert", "is_active"]
        read_only_fields = ["id", "email", "role"]