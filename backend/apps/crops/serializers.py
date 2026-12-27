from rest_framework import serializers

from .models import Crop, CropRecommendation, CropRequirement


class CropRequirementSerializer(serializers.ModelSerializer):
    class Meta:
        model = CropRequirement
        fields = [
            "id",
            "crop",
            "soil_type",
            "min_ph",
            "max_ph",
            "irrigation_req",
            "season",
            "weight",
        ]
        read_only_fields = ["id"]

    def validate(self, attrs):
        instance = getattr(self, "instance", None)
        min_ph = attrs.get("min_ph", getattr(instance, "min_ph", None))
        max_ph = attrs.get("max_ph", getattr(instance, "max_ph", None))
        if min_ph is not None and max_ph is not None and min_ph > max_ph:
            raise serializers.ValidationError({"max_ph": "max_ph must be >= min_ph."})
        return attrs


class CropSerializer(serializers.ModelSerializer):
    requirements = CropRequirementSerializer(many=True, read_only=True)

    class Meta:
        model = Crop
        fields = [
            "id",
            "name",
            "slug",
            "category",
            "season",
            "description",
            "cultivation_guide",
            "harvest_days",
            "is_active",
            "requirements",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "slug", "created_at", "updated_at"]


class RecommendationRequestSerializer(serializers.Serializer):
    farm_id = serializers.IntegerField(required=False, allow_null=True)
    soil_type = serializers.CharField(max_length=60)
    soil_ph = serializers.DecimalField(max_digits=4, decimal_places=2, min_value=0, max_value=14)
    season = serializers.ChoiceField(choices=Crop.Season.choices)
    irrigation = serializers.BooleanField(default=False)


class CropRecommendationSerializer(serializers.ModelSerializer):
    crop_name = serializers.CharField(source="crop.name", read_only=True)
    crop_slug = serializers.CharField(source="crop.slug", read_only=True)

    class Meta:
        model = CropRecommendation
        fields = [
            "id",
            "farm_id",
            "soil_type",
            "soil_ph",
            "season",
            "irrigation",
            "crop",
            "crop_name",
            "crop_slug",
            "match_score",
            "reason",
            "created_at",
        ]
        read_only_fields = fields