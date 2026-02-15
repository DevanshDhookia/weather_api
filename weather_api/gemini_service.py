import json

import requests
from django.conf import settings

GEMINI_API_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    "gemini-2.5-flash-lite:generateContent?key={api_key}"
)


def call_gemini(prompt):
    url = GEMINI_API_URL.format(api_key=settings.GEMINI_API_KEY)

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ]
    }

    response = requests.post(url, json=payload, timeout=30)
    response.raise_for_status()

    data = response.json()
    text = data["candidates"][0]["content"]["parts"][0]["text"]
    return text


def extract_city_from_query(query):
    prompt = (
        "Extract the city name, latitude, and longitude from the following weather query. "
        "Return ONLY a valid JSON object with no markdown formatting, no code blocks, no extra text. "
        "Format: {\"city\": \"CityName\", \"country\": \"CountryName\", \"latitude\": 0.0, \"longitude\": 0.0}\n\n"
        f"Query: {query}"
    )

    text = call_gemini(prompt)
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()

    return json.loads(text)


def extract_cities_from_query(query):
    prompt = (
        "Extract ALL city names, their countries, latitudes, and longitudes from the following query. "
        "Return ONLY a valid JSON array with no markdown formatting, no code blocks, no extra text. "
        "Format: [{\"city\": \"CityName\", \"country\": \"CountryName\", \"latitude\": 0.0, \"longitude\": 0.0}]\n\n"
        f"Query: {query}"
    )

    text = call_gemini(prompt)
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()

    return json.loads(text)


def generate_weather_summary(query, weather_data_list):
    weather_info = json.dumps(weather_data_list, indent=2)

    prompt = (
        f"User asked: \"{query}\"\n\n"
        f"Here is the weather data:\n{weather_info}\n\n"
        "Based on this data, provide a helpful and natural summary answering the user's question. "
        "Be concise and informative."
    )

    return call_gemini(prompt)
