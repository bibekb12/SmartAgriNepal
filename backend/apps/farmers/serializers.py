from rest_framework import serializers

from .models import Farm


class FarmSerializer(serializers.ModelSerializer):
    owner_email = serializers.EmailField(source="owner.email", read_only=True)

    class Meta:
        model = Farm
        fields = [
            "id",
            "owner",
            "owner_email",
            "name",
            "district",
            "municipality",
            "area_hectares",
            "soil_type",
            "soil_ph",
            "irrigation",
            "notes",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "owner", "owner_email", "created_at", "updated_at"]