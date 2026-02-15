from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CityViewSet, CityWeatherView, AIWeatherView, AIWeatherSummaryView

router = DefaultRouter()
router.register(r"cities", CityViewSet, basename="city")

urlpatterns = [
    path("cities/<int:pk>/weather/", CityWeatherView.as_view(), name="city-weather"),
    path("ai/weather/", AIWeatherView.as_view(), name="ai-weather"),
    path("ai/weather/summary/", AIWeatherSummaryView.as_view(), name="ai-weather-summary"),
    path("", include(router.urls)),
]
