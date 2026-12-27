from rest_framework import serializers

from .models import Market, MarketPrice


class MarketSerializer(serializers.ModelSerializer):
    class Meta:
        model = Market
        fields = ["id", "name", "district", "address", "is_active", "created_at"]
        read_only_fields = ["id", "created_at"]


class MarketPriceSerializer(serializers.ModelSerializer):
    market_name = serializers.CharField(source="market.name", read_only=True)
    market_district = serializers.CharField(source="market.district", read_only=True)
    crop_name = serializers.CharField(source="crop.name", read_only=True)
    updated_by_email = serializers.EmailField(source="updated_by.email", read_only=True)

    class Meta:
        model = MarketPrice
        fields = [
            "id",
            "market",
            "market_name",
            "market_district",
            "crop",
            "crop_name",
            "price_per_unit",
            "unit",
            "updated_by",
            "updated_by_email",
            "updated_at",
        ]
        read_only_fields = ["id", "updated_by", "updated_at"]


class MarketPriceCSVUploadSerializer(serializers.Serializer):
    file = serializers.FileField()