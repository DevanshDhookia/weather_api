from datetime import timedelta

import requests
from django.utils import timezone

from .models import WeatherData

OPEN_METEO_BASE_URL = "https://api.open-meteo.com/v1/forecast"
CACHE_DURATION = timedelta(minutes=30)


def fetch_weather(city):
    cache_threshold = timezone.now() - CACHE_DURATION
    cached_data = WeatherData.objects.filter(
        city=city,
        fetched_at__gte=cache_threshold,
    ).first()

    if cached_data:
        return {
            "temperature": cached_data.temperature,
            "windspeed": cached_data.windspeed,
            "cached": True,
        }

    params = {
        "latitude": city.latitude,
        "longitude": city.longitude,
        "current_weather": True,
    }

    response = requests.get(OPEN_METEO_BASE_URL, params=params, timeout=10)
    response.raise_for_status()

    data = response.json()
    current = data["current_weather"]

    WeatherData.objects.create(
        city=city,
        temperature=current["temperature"],
        windspeed=current["windspeed"],
    )

    return {
        "temperature": current["temperature"],
        "windspeed": current["windspeed"],
        "cached": False,
    }
