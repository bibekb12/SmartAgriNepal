from rest_framework import serializers

from .models import WeatherRecord


class WeatherRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = WeatherRecord
        fields = [
            "id",
            "location",
            "country",
            "lat",
            "lon",
            "temp_c",
            "feels_like_c",
            "humidity",
            "rainfall_mm",
            "wind_speed_mps",
            "condition",
            "description",
            "icon",
            "forecast_json",
            "fetched_at",
        ]


class WeatherProxyResponseSerializer(serializers.Serializer):
    stale = serializers.BooleanField()
    source = serializers.CharField()
    farming_tip = serializers.CharField()
    data = WeatherRecordSerializer()