from datetime import timedelta
from decimal import Decimal
import logging
import urllib.error
import urllib.parse
import urllib.request
import json

from django.conf import settings
from django.utils import timezone

from .models import WeatherRecord

logger = logging.getLogger("apps.weather")

DEFAULT_CACHE_TTL_MINUTES = 30


def normalize_location(location: str) -> str:
    return " ".join(location.strip().lower().split())


def build_farming_tip(record: WeatherRecord) -> str:
    rainfall = record.rainfall_mm or Decimal("0.00")
    temp = record.temp_c
    humidity = record.humidity

    if rainfall >= Decimal("5.00"):
        return "Rain expected or active — delay foliar spraying and check field drainage."
    if temp >= Decimal("34.00") and humidity < 50:
        return "High heat and dry air — irrigate in early morning or late evening to cut evaporation."
    if humidity >= 85 and temp >= Decimal("22.00"):
        return "Warm, humid conditions — monitor crops for fungal/blight symptoms."
    if temp <= Decimal("8.00"):
        return "Cool temperatures — protect sensitive seedlings and nurseries overnight."
    return "Conditions are favorable for routine field work, weeding, and scheduled care."


def _fetch_openweather_payload(location: str, api_key: str) -> dict:
    query = urllib.parse.urlencode(
        {
            "q": f"{location},NP",
            "appid": api_key,
            "units": "metric",
        }
    )
    current_url = f"https://api.openweathermap.org/data/2.5/weather?{query}"

    req = urllib.request.Request(current_url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=8) as resp:
        current_data = json.loads(resp.read().decode("utf-8"))

    forecast_list = []
    try:
        forecast_url = f"https://api.openweathermap.org/data/2.5/forecast?{query}&cnt=8"
        f_req = urllib.request.Request(forecast_url, headers={"Accept": "application/json"})
        with urllib.request.urlopen(f_req, timeout=8) as f_resp:
            forecast_data = json.loads(f_resp.read().decode("utf-8"))
        for item in forecast_data.get("list", []):
            weather_arr = item.get("weather") or [{}]
            rain_mm = (item.get("rain") or {}).get("3h", 0)
            forecast_list.append(
                {
                    "dt_txt": item.get("dt_txt"),
                    "temp_c": item.get("main", {}).get("temp"),
                    "humidity": item.get("main", {}).get("humidity"),
                    "rainfall_mm": rain_mm,
                    "condition": weather_arr[0].get("main", ""),
                    "icon": weather_arr[0].get("icon", ""),
                }
            )
    except Exception:
        # Forecast is optional; current weather still succeeds.
        forecast_list = []

    return {"current": current_data, "forecast": forecast_list}


def get_weather_for_location(location: str) -> dict:
    cleaned = " ".join(location.strip().split())
    normalized = normalize_location(cleaned)
    ttl_minutes = getattr(settings, "WEATHER_CACHE_TTL_MINUTES", DEFAULT_CACHE_TTL_MINUTES)
    cutoff = timezone.now() - timedelta(minutes=ttl_minutes)

    latest_record = WeatherRecord.objects.filter(normalized_location=normalized).first()
    if latest_record and latest_record.fetched_at >= cutoff:
        return {
            "record": latest_record,
            "stale": False,
            "source": "cache",
            "farming_tip": build_farming_tip(latest_record),
        }

    api_key = getattr(settings, "OPENWEATHER_API_KEY", "")
    if not api_key:
        if latest_record:
            return {
                "record": latest_record,
                "stale": True,
                "source": "stale_cache",
                "farming_tip": build_farming_tip(latest_record),
            }
        raise RuntimeError("OPENWEATHER_API_KEY is not configured and no cached record exists.")

    try:
        payload = _fetch_openweather_payload(cleaned, api_key)
        current = payload["current"]
        main = current.get("main", {})
        weather_arr = current.get("weather") or [{}]
        rain_mm = (current.get("rain") or {}).get("1h") or (current.get("rain") or {}).get("3h") or 0
        wind_speed = (current.get("wind") or {}).get("speed") or 0
        coord = current.get("coord") or {}

        record = WeatherRecord.objects.create(
            location=current.get("name") or cleaned.title(),
            normalized_location=normalized,
            country=(current.get("sys") or {}).get("country") or "NP",
            lat=Decimal(str(coord["lat"])) if coord.get("lat") is not None else None,
            lon=Decimal(str(coord["lon"])) if coord.get("lon") is not None else None,
            temp_c=Decimal(str(main.get("temp", 0))),
            feels_like_c=Decimal(str(main["feels_like"])) if main.get("feels_like") is not None else None,
            humidity=int(main.get("humidity", 0)),
            rainfall_mm=Decimal(str(rain_mm)),
            wind_speed_mps=Decimal(str(wind_speed)),
            condition=weather_arr[0].get("main", "Unknown"),
            description=weather_arr[0].get("description", ""),
            icon=weather_arr[0].get("icon", ""),
            forecast_json=payload["forecast"],
            fetched_at=timezone.now(),
        )
        return {
            "record": record,
            "stale": False,
            "source": "openweather",
            "farming_tip": build_farming_tip(record),
        }
    except (WeatherUpstreamError, urllib.error.URLError, TimeoutError, ValueError, KeyError, json.JSONDecodeError) as exc:
        logger.warning("OpenWeather fetch failed for '%s': %s", cleaned, exc)
        if latest_record:
            return {
                "record": latest_record,
                "stale": True,
                "source": "stale_cache",
                "farming_tip": build_farming_tip(latest_record),
            }
        raise WeatherUpstreamError("Unable to fetch weather data right now.") from exc


class WeatherUpstreamError(Exception):
    pass