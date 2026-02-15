import requests
from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import City
from .serializers import CitySerializer, WeatherResponseSerializer
from .services import fetch_weather
from .gemini_service import extract_city_from_query, extract_cities_from_query, generate_weather_summary


class CityViewSet(viewsets.ModelViewSet):

    queryset = City.objects.all()
    serializer_class = CitySerializer


class CityWeatherView(APIView):

    def get(self, request, pk):
        try:
            city = City.objects.get(pk=pk)
        except City.DoesNotExist:
            return Response(
                {"error": "City not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        try:
            weather_data = fetch_weather(city)
        except requests.RequestException as exc:
            return Response(
                {"error": f"Failed to fetch weather data: {str(exc)}"},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        response_data = {
            "city": city.name,
            "country": city.country,
            "temperature": weather_data["temperature"],
            "windspeed": weather_data["windspeed"],
            "cached": weather_data["cached"],
        }

        serializer = WeatherResponseSerializer(response_data)
        return Response(serializer.data)


class AIWeatherView(APIView):

    def post(self, request):
        query = request.data.get("query")
        if not query:
            return Response(
                {"error": "Query is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            city_info = extract_city_from_query(query)
        except Exception as exc:
            return Response(
                {"error": f"Failed to process query with Gemini: {str(exc)}"},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        city = City.objects.filter(
            name=city_info["city"],
            country=city_info["country"],
        ).first()

        if not city:
            city = City.objects.create(
                name=city_info["city"],
                country=city_info["country"],
                latitude=city_info["latitude"],
                longitude=city_info["longitude"],
            )

        try:
            weather_data = fetch_weather(city)
        except requests.RequestException as exc:
            return Response(
                {"error": f"Failed to fetch weather data: {str(exc)}"},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        return Response({
            "city": city.name,
            "country": city.country,
            "temperature": weather_data["temperature"],
            "windspeed": weather_data["windspeed"],
            "cached": weather_data["cached"],
        })


class AIWeatherSummaryView(APIView):

    def post(self, request):
        query = request.data.get("query")
        if not query:
            return Response(
                {"error": "Query is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            cities_info = extract_cities_from_query(query)
        except Exception as exc:
            return Response(
                {"error": f"Failed to process query with Gemini: {str(exc)}"},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        cities_weather = []
        for city_info in cities_info:
            city = City.objects.filter(
                name=city_info["city"],
                country=city_info["country"],
            ).first()

            if not city:
                city = City.objects.create(
                    name=city_info["city"],
                    country=city_info["country"],
                    latitude=city_info["latitude"],
                    longitude=city_info["longitude"],
                )

            try:
                weather_data = fetch_weather(city)
            except requests.RequestException:
                continue

            cities_weather.append({
                "city": city.name,
                "country": city.country,
                "temperature": weather_data["temperature"],
                "windspeed": weather_data["windspeed"],
                "cached": weather_data["cached"],
            })

        try:
            summary = generate_weather_summary(query, cities_weather)
        except Exception as exc:
            return Response(
                {"error": f"Failed to generate summary: {str(exc)}"},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        return Response({
            "summary": summary,
            "cities": cities_weather,
        })
