from django.urls import path

from .views import WeatherHistoryView, WeatherProxyView

urlpatterns = [
    path("", WeatherProxyView.as_view(), name="weather-proxy"),
    path("history/", WeatherHistoryView.as_view(), name="weather-history"),
]