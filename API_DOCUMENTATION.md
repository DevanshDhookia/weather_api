# API Docs

All endpoints are relative to `http://localhost:8000`

---

## City Endpoints (CRUD)

### GET /cities/
Returns all cities in the database.

```json
// 200 OK
[
    {
        "id": 1,
        "name": "Chennai",
        "country": "India",
        "latitude": 13.08,
        "longitude": 80.27
    }
]
```

Returns `[]` if no cities exist yet.

---

### POST /cities/
Add a new city.

**Body:**
```json
{
    "name": "Delhi",
    "country": "India",
    "latitude": 28.61,
    "longitude": 77.20
}
```

```json
// 201 Created
{
    "id": 3,
    "name": "Delhi",
    "country": "India",
    "latitude": 28.61,
    "longitude": 77.20
}
```

If you skip required fields:
```json
// 400
{
    "country": ["This field is required."],
    "latitude": ["This field is required."],
    "longitude": ["This field is required."]
}
```

If latitude/longitude is not a number:
```json
// 400
{
    "latitude": ["A valid number is required."]
}
```

---

### GET /cities/\<id\>/
Get one city by ID.

```json
// 200 OK
{
    "id": 1,
    "name": "Chennai",
    "country": "India",
    "latitude": 13.08,
    "longitude": 80.27
}
```

If city doesn't exist:
```json
// 404
{ "detail": "Not found." }
```

---

### PUT /cities/\<id\>/
Update a city. All fields are required here (full update).

```json
// 200 OK
{
    "id": 3,
    "name": "New Delhi",
    "country": "India",
    "latitude": 28.61,
    "longitude": 77.20
}
```

Returns `404` if city doesn't exist, `400` if fields are missing.

---

### PATCH /cities/\<id\>/
Partial update — only send the fields you want to change.

```json
// Request: {"name": "Old Delhi"}
// 200 OK
{
    "id": 3,
    "name": "Old Delhi",
    "country": "India",
    "latitude": 28.61,
    "longitude": 77.20
}
```

---

### DELETE /cities/\<id\>/
Delete a city. Returns `204 No Content` on success (empty body). Returns `404` if city not found.

---

## Weather Endpoint (with caching)

### GET /cities/\<id\>/weather/
Fetches live weather from Open-Meteo. Results are cached in DB for 30 minutes.

**First call (fresh fetch):**
```json
// 200 OK
{
    "city": "Chennai",
    "country": "India",
    "temperature": 31.4,
    "windspeed": 8.2,
    "cached": false
}
```

**Calling again within 30 min (from cache):**
```json
// 200 OK
{
    "city": "Chennai",
    "country": "India",
    "temperature": 31.4,
    "windspeed": 8.2,
    "cached": true
}
```

**City not found:**
```json
// 404
{ "error": "City not found." }
```

**Open-Meteo API is down or unreachable:**
```json
// 502
{ "error": "Failed to fetch weather data: Connection timed out" }
```

---

## AI Endpoints (Gemini LLM)

These endpoints use Google Gemini to understand natural language weather queries. The city is auto-extracted from the query text, and if it's new, it gets added to the DB automatically.

### POST /ai/weather/
Ask about weather in a single city using natural language.

**Body:**
```json
{ "query": "What is the weather in New York today?" }
```

**Response:**
```json
// 200 OK
{
    "city": "New York",
    "country": "United States",
    "temperature": -0.5,
    "windspeed": 4.7,
    "cached": false
}
```

Uses the same 30-min caching as the regular weather endpoint, so if you ask again it'll say `"cached": true`.

**No query provided:**
```json
// 400
{ "error": "Query is required." }
```

**Gemini API key is wrong or missing:**
```json
// 502
{ "error": "Failed to process query with Gemini: 400 Client Error: Bad Request for url: ..." }
```

**Gemini is down / times out:**
```json
// 502
{ "error": "Failed to process query with Gemini: Connection timed out" }
```

**Query doesn't contain a real city (gibberish etc):**
```json
// 502
{ "error": "Failed to process query with Gemini: Expecting value: line 1 column 1 (char 0)" }
```

**Weather API fails after Gemini extracts the city:**
```json
// 502
{ "error": "Failed to fetch weather data: Connection timed out" }
```

**Sending wrong content type (like plain text instead of JSON):**
```json
// 415
{ "detail": "Unsupported media type \"text/plain\" in request." }
```

---

### POST /ai/weather/summary/
Compare weather across multiple cities. Gemini extracts all cities from the query, fetches weather for each, then generates a natural language summary.

**Body:**
```json
{ "query": "Compare the weather in Chennai, Mumbai and London and tell me which is hotter." }
```

**Response:**
```json
// 200 OK
{
    "summary": "Chennai is the hottest city among the three, with a temperature of 31.6°C. Mumbai is cooler at 27.5°C, and London is significantly colder at just 4.0°C.",
    "cities": [
        {
            "city": "Chennai",
            "country": "India",
            "temperature": 31.6,
            "windspeed": 8.9,
            "cached": true
        },
        {
            "city": "Mumbai",
            "country": "India",
            "temperature": 27.5,
            "windspeed": 10.7,
            "cached": true
        },
        {
            "city": "London",
            "country": "United Kingdom",
            "temperature": 4.0,
            "windspeed": 12.2,
            "cached": true
        }
    ]
}
```

**If weather fetch fails for one city**, it just skips that city and generates summary with whatever data it got:
```json
// 200 OK — only 2 of 3 cities returned
{
    "summary": "Based on available data, Chennai is hotter than London...",
    "cities": [ ... ]
}
```

**If ALL cities fail**, you get an empty list but still a summary:
```json
// 200 OK
{
    "summary": "Unfortunately, I was unable to retrieve weather data for the requested cities.",
    "cities": []
}
```

**No query / Gemini fails / summary generation fails** — same error patterns as `/ai/weather/` above (400 or 502).

---

## General errors

**Wrong HTTP method on any endpoint:**
```json
// 405
{ "detail": "Method \"POST\" not allowed." }
```

**Malformed JSON in request body:**
```json
// 400
{ "detail": "JSON parse error - Expecting property name enclosed in double quotes: ..." }
```

**Random URL that doesn't exist:**
```json
// 404
{ "detail": "Not found." }
```

---

## Notes

- Temperature is in °C, windspeed is in km/h (from Open-Meteo)
- Cache duration is 30 minutes, stored in SQLite via the `WeatherData` model
- AI endpoints auto-create cities in the database if they don't already exist
- Gemini model used: `gemini-2.5-flash-lite`
