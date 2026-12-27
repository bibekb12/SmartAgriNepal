import csv
import io

from django.http import HttpResponse
from rest_framework import status
from rest_framework.generics import (
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView,
)
from rest_framework.parsers import MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsAdminUserRole

from .models import Market, MarketPrice
from .serializers import (
    MarketPriceCSVUploadSerializer,
    MarketPriceSerializer,
    MarketSerializer,
)
from .services import import_market_prices_csv


class MarketListCreateView(ListCreateAPIView):
    serializer_class = MarketSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsAuthenticated(), IsAdminUserRole()]

    def get_queryset(self):
        qs = Market.objects.all()
        district = self.request.query_params.get("district")
        if district:
            qs = qs.filter(district__iexact=district.strip())
        if self.request.query_params.get("include_inactive") != "true":
            qs = qs.filter(is_active=True)
        return qs


class MarketDetailView(RetrieveUpdateDestroyAPIView):
    queryset = Market.objects.all()
    serializer_class = MarketSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsAuthenticated(), IsAdminUserRole()]


class MarketPriceListCreateView(ListCreateAPIView):
    serializer_class = MarketPriceSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsAuthenticated(), IsAdminUserRole()]

    def get_queryset(self):
        qs = MarketPrice.objects.select_related("market", "crop", "updated_by")
        params = self.request.query_params

        if crop_id := params.get("crop"):
            qs = qs.filter(crop_id=crop_id)
        if market_id := params.get("market"):
            qs = qs.filter(market_id=market_id)
        if district := params.get("district"):
            qs = qs.filter(market__district__iexact=district.strip())
        if search := params.get("q"):
            qs = qs.filter(crop__name__icontains=search.strip())
        return qs

    def perform_create(self, serializer):
        serializer.save(updated_by=self.request.user)


class MarketPriceDetailView(RetrieveUpdateDestroyAPIView):
    queryset = MarketPrice.objects.select_related("market", "crop", "updated_by")
    serializer_class = MarketPriceSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsAuthenticated(), IsAdminUserRole()]

    def perform_update(self, serializer):
        serializer.save(updated_by=self.request.user)


class MarketPriceCSVImportView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUserRole]
    parser_classes = [MultiPartParser]

    def post(self, request):
        serializer = MarketPriceCSVUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            summary = import_market_prices_csv(serializer.validated_data["file"], request.user)
        except (UnicodeDecodeError, ValueError) as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(summary, status=status.HTTP_200_OK)


class MarketPriceCSVExportView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        qs = MarketPrice.objects.select_related("market", "crop").order_by("market__district", "crop__name")
        if district := request.query_params.get("district"):
            qs = qs.filter(market__district__iexact=district.strip())

        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["market_name", "district", "crop_name", "unit", "price_per_unit", "updated_at"])
        for row in qs:
            writer.writerow(
                [
                    row.market.name,
                    row.market.district,
                    row.crop.name,
                    row.unit,
                    row.price_per_unit,
                    row.updated_at.isoformat(),
                ]
            )

        response = HttpResponse(buf.getvalue(), content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = 'attachment; filename="market_prices.csv"'
        return response