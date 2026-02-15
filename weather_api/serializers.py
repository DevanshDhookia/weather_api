from rest_framework import serializers

from .models import City


class CitySerializer(serializers.ModelSerializer):

    class Meta:
        model = City
        fields = ["id", "name", "country", "latitude", "longitude"]


class WeatherResponseSerializer(serializers.Serializer):

    city = serializers.CharField()
    country = serializers.CharField()
    temperature = serializers.FloatField()
    windspeed = serializers.FloatField()
    cached = serializers.BooleanField()

