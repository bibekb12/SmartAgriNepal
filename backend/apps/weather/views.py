from .models import WeatherRecord
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import WeatherProxyResponseSerializer, WeatherRecordSerializer
from .services import WeatherUpstreamError, get_weather_for_location


class WeatherProxyView(APIView):
    """
    GET /api/weather/?location=Lalitpur
    Allowed methods: GET, HEAD, OPTIONS
    """

    http_method_names = ["get", "head", "options"]
    permission_classes = [AllowAny]

    def get(self, request):
        location = (request.query_params.get("location") or "").strip()
        if not location:
            return Response(
                {"detail": "Query parameter 'location' is required (e.g., ?location=Lalitpur)."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            result = get_weather_for_location(location)
        except WeatherUpstreamError as exc:
            return Response(
                {"detail": str(exc), "stale": True},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        except RuntimeError as exc:
            return Response(
                {"detail": str(exc), "stale": True},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        payload = {
            "stale": result["stale"],
            "source": result["source"],
            "farming_tip": result["farming_tip"],
            "data": WeatherRecordSerializer(result["record"]).data,
        }
        serializer = WeatherProxyResponseSerializer(payload)
        return Response(serializer.data, status=status.HTTP_200_OK)


class WeatherHistoryView(APIView):
    """
    GET /api/weather/history/?location=Lalitpur
    Allowed methods: GET, HEAD, OPTIONS
    """

    http_method_names = ["get", "head", "options"]
    permission_classes = [AllowAny]

    def get(self, request):
        qs = WeatherRecord.objects.all()
        if location := (request.query_params.get("location") or "").strip():
            qs = qs.filter(normalized_location=" ".join(location.lower().split()))
        records = qs[:24]
        return Response(WeatherRecordSerializer(records, many=True).data, status=status.HTTP_200_OK)