from django.urls import path

from .views import (
    MarketDetailView,
    MarketListCreateView,
    MarketPriceCSVExportView,
    MarketPriceCSVImportView,
    MarketPriceDetailView,
    MarketPriceListCreateView,
)

urlpatterns = [
    path("markets/", MarketListCreateView.as_view(), name="market-list-create"),
    path("markets/<int:pk>/", MarketDetailView.as_view(), name="market-detail"),
    path("market-prices/", MarketPriceListCreateView.as_view(), name="market-price-list-create"),
    path("market-prices/<int:pk>/", MarketPriceDetailView.as_view(), name="market-price-detail"),
    path("market-prices/import/", MarketPriceCSVImportView.as_view(), name="market-price-import"),
    path("market-prices/export/", MarketPriceCSVExportView.as_view(), name="market-price-export"),
]