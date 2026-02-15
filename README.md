# Weather API

Django REST Framework backend for managing cities and fetching live weather data, with database caching and Gemini AI integration for natural language queries.

## Setup

```bash
# create venv and install deps
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# add your gemini api key
echo "GEMINI_API_KEY=your_key" > .env

# run migrations and start
python manage.py migrate
python manage.py runserver
```

## Endpoints

| Method | URL | What it does |
|--------|-----|-------------|
| GET | `/cities/` | list all cities |
| POST | `/cities/` | add a city |
| GET | `/cities/<id>/` | get one city |
| PUT/PATCH | `/cities/<id>/` | update a city |
| DELETE | `/cities/<id>/` | delete a city |
| GET | `/cities/<id>/weather/` | get weather (cached for 30 min) |
| POST | `/ai/weather/` | ask about weather in natural language |
| POST | `/ai/weather/summary/` | compare weather across multiple cities |

Full request/response examples and edge cases are in [API_DOCUMENTATION.md](API_DOCUMENTATION.md).

## Screenshots

### Weather endpoint with caching
![weather endpoint](screenshots/level1_2_weather_endpoint.png)

### AI single city query
![ai weather](screenshots/level3_ai_weather.png)

### AI multi-city comparison
![ai summary](screenshots/level3_ai_summary.png)

## How I built this

**Level 1** — Started with a `City` model and used DRF's `ModelViewSet` for the CRUD part. For weather, I created a separate `services.py` to handle the Open-Meteo API call so the view stays clean. The endpoint takes the city's lat/lon and hits Open-Meteo's forecast API to get current temperature and windspeed.

**Level 2** — Added a `WeatherData` model that stores temperature, windspeed, and a timestamp. Before making an API call, the service checks if there's a cached entry less than 30 minutes old. If yes, returns that with `cached: true`. Otherwise fetches fresh data, saves it, and returns with `cached: false`.

**Level 3** — Created `gemini_service.py` to handle all the Gemini API stuff. For single city queries (`/ai/weather/`), Gemini extracts the city name and coordinates from the user's natural language input, then the backend fetches weather using the same caching logic from Level 2. For multi-city (`/ai/weather/summary/`), Gemini extracts all mentioned cities, weather is fetched for each, and then Gemini generates a comparison summary from the data.

## Issues I ran into

1. **Duplicate cities in DB** — While testing, I ended up with duplicate "Chennai" entries. `get_or_create` was throwing `MultipleObjectsReturned` errors. Fixed it by using `filter().first()` instead.

2. **Gemini adding markdown to JSON** — Sometimes Gemini wraps its JSON output in markdown code blocks even when the prompt says not to. Had to add code to strip those out before parsing.

3. **API key handling** — Used `python-decouple` to load the Gemini key from `.env` so it doesn't get committed to git.
