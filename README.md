# Weather API — Backend Technical Assessment

A scalable Django REST Framework backend service that manages city data, fetches live weather from Open-Meteo, implements database-level caching, and integrates Google Gemini for intelligent natural language weather queries.

## Tech Stack

- **Django 4.2** + **Django REST Framework 3.16**
- **Open-Meteo API** (free, no API key required)
- **Google Gemini API** (gemini-2.5-flash-lite)
- **SQLite** (default Django DB)

## Setup

```bash
# Clone the repo
git clone <repo-url>
cd Weather

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Add your Gemini API key
echo "GEMINI_API_KEY=your_key_here" > .env

# Run migrations
python manage.py migrate

# Start the server
python manage.py runserver
```

## API Endpoints

### Level 1 — City CRUD & Live Weather

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/cities/` | List all cities |
| POST | `/cities/` | Create a city |
| GET | `/cities/<id>/` | Get a city |
| PUT | `/cities/<id>/` | Update a city |
| DELETE | `/cities/<id>/` | Delete a city |
| GET | `/cities/<id>/weather/` | Fetch live weather for a city |

### Level 2 — Database Caching

The `/cities/<id>/weather/` endpoint now includes a 30-minute database cache. The response includes a `cached` boolean flag indicating the data source.

### Level 3 — Gemini LLM Integration

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/ai/weather/` | Single city natural language query |
| POST | `/ai/weather/summary/` | Multi-city comparison with AI summary |

## Screenshots

### Level 1 & 2 — Weather Endpoint (with caching)
![Weather API](screenshots/level1_2_weather_endpoint.png)

### Level 3 — AI Weather Query
![AI Weather](screenshots/level3_ai_weather.png)

### Level 3 — AI Weather Summary (Multi-city)
![AI Summary](screenshots/level3_ai_summary.png)

## Approach

### Level 1 — Live Weather Fetch
Built a `City` model with geographic coordinates and a `CityViewSet` for full CRUD operations using DRF's `ModelViewSet`. Created a separate `services.py` module to encapsulate the Open-Meteo API call, keeping the view layer clean. The service extracts `temperature` and `windspeed` from the API response and returns a structured dict.

### Level 2 — Database-Level Caching
Added a `WeatherData` model with a `ForeignKey` to `City` and a `fetched_at` timestamp. The `fetch_weather()` service function first checks for any cached entry within the last 30 minutes using a `filter()` query. If fresh data exists, it's returned immediately with `cached: true`. Otherwise, fresh data is fetched from Open-Meteo, stored in the database, and returned with `cached: false`.

### Level 3 — Gemini Integration
Created a dedicated `gemini_service.py` module that handles all Gemini API interactions. The service uses carefully crafted prompts to extract city names and coordinates from natural language queries. For Part A (single city), Gemini extracts one city, and the backend fetches its weather using the Level 2 caching strategy. For Part B (multi-city summary), Gemini extracts all cities, the backend fetches weather for each, and then passes the data back to Gemini which generates a natural language comparison summary.

## Challenges

1. **Duplicate City Handling**: During testing, duplicate city entries were created. The initial `get_or_create` approach in the AI views caused `MultipleObjectsReturned` errors. This was resolved by switching to `filter().first()` with a fallback to `create()`.

2. **Gemini Response Parsing**: Gemini occasionally wraps JSON responses in markdown code blocks (` ```json ... ``` `). Added a stripping mechanism to handle this and extract clean JSON.

3. **Separation of Concerns**: Kept the codebase modular by separating the Open-Meteo integration (`services.py`), Gemini integration (`gemini_service.py`), and API views (`views.py`), making each component independently testable and maintainable.
