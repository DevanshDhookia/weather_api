# API Documentation

Base URL: `http://localhost:8000`

---

## Level 1 — City CRUD Endpoints

### 1. List All Cities

```
GET /cities/
```

**Success Response** — `200 OK`

```json
[
    {
        "id": 1,
        "name": "Chennai",
        "country": "India",
        "latitude": 13.08,
        "longitude": 80.27
    },
    {
        "id": 2,
        "name": "Mumbai",
        "country": "India",
        "latitude": 19.07,
        "longitude": 72.87
    }
]
```

**Edge Case — Empty Database** — `200 OK`

```json
[]
```

---

### 2. Create a City

```
POST /cities/
Content-Type: application/json
```

**Request Body**

```json
{
    "name": "Delhi",
    "country": "India",
    "latitude": 28.61,
    "longitude": 77.20
}
```

**Success Response** — `201 Created`

```json
{
    "id": 3,
    "name": "Delhi",
    "country": "India",
    "latitude": 28.61,
    "longitude": 77.20
}
```

**Edge Case — Missing Required Fields** — `400 Bad Request`

```json
// Request: {"name": "Delhi"}
{
    "country": ["This field is required."],
    "latitude": ["This field is required."],
    "longitude": ["This field is required."]
}
```

**Edge Case — Invalid Data Types** — `400 Bad Request`

```json
// Request: {"name": "Delhi", "country": "India", "latitude": "abc", "longitude": 77.20}
{
    "latitude": ["A valid number is required."]
}
```

**Edge Case — Empty Request Body** — `400 Bad Request`

```json
{
    "name": ["This field is required."],
    "country": ["This field is required."],
    "latitude": ["This field is required."],
    "longitude": ["This field is required."]
}
```

---

### 3. Retrieve a Single City

```
GET /cities/<id>/
```

**Success Response** — `200 OK`

```json
{
    "id": 1,
    "name": "Chennai",
    "country": "India",
    "latitude": 13.08,
    "longitude": 80.27
}
```

**Edge Case — City Not Found** — `404 Not Found`

```json
// GET /cities/999/
{
    "detail": "Not found."
}
```

---

### 4. Update a City (Full Update)

```
PUT /cities/<id>/
Content-Type: application/json
```

**Request Body**

```json
{
    "name": "New Delhi",
    "country": "India",
    "latitude": 28.61,
    "longitude": 77.20
}
```

**Success Response** — `200 OK`

```json
{
    "id": 3,
    "name": "New Delhi",
    "country": "India",
    "latitude": 28.61,
    "longitude": 77.20
}
```

**Edge Case — City Not Found** — `404 Not Found`

```json
{
    "detail": "Not found."
}
```

**Edge Case — Missing Fields in PUT** — `400 Bad Request`

```json
// Request: {"name": "New Delhi"}
{
    "country": ["This field is required."],
    "latitude": ["This field is required."],
    "longitude": ["This field is required."]
}
```

---

### 5. Partial Update a City

```
PATCH /cities/<id>/
Content-Type: application/json
```

**Request Body**

```json
{
    "name": "Old Delhi"
}
```

**Success Response** — `200 OK`

```json
{
    "id": 3,
    "name": "Old Delhi",
    "country": "India",
    "latitude": 28.61,
    "longitude": 77.20
}
```

**Edge Case — City Not Found** — `404 Not Found`

```json
{
    "detail": "Not found."
}
```

---

### 6. Delete a City

```
DELETE /cities/<id>/
```

**Success Response** — `204 No Content`

_(Empty response body)_

**Edge Case — City Not Found** — `404 Not Found`

```json
{
    "detail": "Not found."
}
```

**Edge Case — Deleting Already Deleted City** — `404 Not Found`

```json
{
    "detail": "Not found."
}
```

---

## Level 2 — Weather Fetch with Caching

### 7. Get Weather for a City

```
GET /cities/<id>/weather/
```

**Success Response (Fresh Fetch)** — `200 OK`

```json
{
    "city": "Chennai",
    "country": "India",
    "temperature": 31.4,
    "windspeed": 8.2,
    "cached": false
}
```

**Success Response (Cached — within 30 minutes)** — `200 OK`

```json
{
    "city": "Chennai",
    "country": "India",
    "temperature": 31.4,
    "windspeed": 8.2,
    "cached": true
}
```

**Edge Case — City Not Found** — `404 Not Found`

```json
// GET /cities/999/weather/
{
    "error": "City not found."
}
```

**Edge Case — Open-Meteo API Down / Unreachable** — `502 Bad Gateway`

```json
{
    "error": "Failed to fetch weather data: Connection timed out"
}
```

**Edge Case — Open-Meteo Returns Error (e.g., invalid coordinates)** — `502 Bad Gateway`

```json
{
    "error": "Failed to fetch weather data: 400 Client Error: Bad Request for url: ..."
}
```

---

## Level 3 — LLM (Gemini) Integration

### 8. AI Weather Query (Single City)

```
POST /ai/weather/
Content-Type: application/json
```

**Request Body**

```json
{
    "query": "What is the weather in New York today?"
}
```

**Success Response** — `200 OK`

```json
{
    "city": "New York",
    "country": "United States",
    "temperature": -0.5,
    "windspeed": 4.7,
    "cached": false
}
```

**Success Response (Cached)** — `200 OK`

```json
{
    "city": "New York",
    "country": "United States",
    "temperature": -0.5,
    "windspeed": 4.7,
    "cached": true
}
```

**Edge Case — Missing Query** — `400 Bad Request`

```json
// Request: {} or {"query": ""}
{
    "error": "Query is required."
}
```

**Edge Case — No Request Body** — `400 Bad Request`

```json
{
    "error": "Query is required."
}
```

**Edge Case — Gemini API Key Invalid** — `502 Bad Gateway`

```json
{
    "error": "Failed to process query with Gemini: 400 Client Error: Bad Request for url: https://generativelanguage.googleapis.com/..."
}
```

**Edge Case — Gemini API Unreachable / Timeout** — `502 Bad Gateway`

```json
{
    "error": "Failed to process query with Gemini: Connection timed out"
}
```

**Edge Case — Gemini Returns Unparseable Response** — `502 Bad Gateway`

```json
{
    "error": "Failed to process query with Gemini: Expecting value: line 1 column 1 (char 0)"
}
```

**Edge Case — Query Without a Valid City** — `502 Bad Gateway`

```json
// Request: {"query": "hello how are you"}
// Gemini may fail to extract city data, leading to JSON parse error
{
    "error": "Failed to process query with Gemini: Expecting value: line 1 column 1 (char 0)"
}
```

**Edge Case — Weather Fetch Fails After Gemini Succeeds** — `502 Bad Gateway`

```json
{
    "error": "Failed to fetch weather data: Connection timed out"
}
```

**Edge Case — Wrong Content-Type** — `415 Unsupported Media Type`

```json
{
    "detail": "Unsupported media type \"text/plain\" in request."
}
```

---

### 9. AI Weather Summary (Multi-City Comparison)

```
POST /ai/weather/summary/
Content-Type: application/json
```

**Request Body**

```json
{
    "query": "Compare the weather in Chennai, Mumbai and London and tell me which is hotter."
}
```

**Success Response** — `200 OK`

```json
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

**Edge Case — Missing Query** — `400 Bad Request`

```json
{
    "error": "Query is required."
}
```

**Edge Case — Gemini API Failure** — `502 Bad Gateway`

```json
{
    "error": "Failed to process query with Gemini: 400 Client Error: Bad Request for url: ..."
}
```

**Edge Case — Summary Generation Fails** — `502 Bad Gateway`

```json
// Gemini successfully extracts cities and weather is fetched,
// but the second Gemini call (summary generation) fails
{
    "error": "Failed to generate summary: Connection timed out"
}
```

**Edge Case — One City's Weather Fetch Fails** — `200 OK` (partial)

```json
// If one of 3 cities fails to fetch weather, it is skipped.
// The summary is generated with the remaining cities.
{
    "summary": "Based on available data, Chennai is hotter than London...",
    "cities": [
        {
            "city": "Chennai",
            "country": "India",
            "temperature": 31.6,
            "windspeed": 8.9,
            "cached": true
        },
        {
            "city": "London",
            "country": "United Kingdom",
            "temperature": 4.0,
            "windspeed": 12.2,
            "cached": false
        }
    ]
}
```

**Edge Case — All Cities' Weather Fetch Fails** — `200 OK`

```json
// All weather fetches fail, summary is generated with empty data
{
    "summary": "Unfortunately, I was unable to retrieve weather data for the requested cities.",
    "cities": []
}
```

**Edge Case — Single City in Summary Query** — `200 OK`

```json
// Request: {"query": "Tell me the weather in Paris"}
{
    "summary": "Paris currently has a temperature of 5.2°C with windspeed of 15.3 km/h.",
    "cities": [
        {
            "city": "Paris",
            "country": "France",
            "temperature": 5.2,
            "windspeed": 15.3,
            "cached": false
        }
    ]
}
```

---

## Common Edge Cases (All Endpoints)

### Method Not Allowed — `405`

```json
// Example: sending POST to GET-only endpoint
// POST /cities/1/weather/
{
    "detail": "Method \"POST\" not allowed."
}
```

### Invalid JSON Body — `400 Bad Request`

```json
// Sending malformed JSON like: {name: Delhi}
{
    "detail": "JSON parse error - Expecting property name enclosed in double quotes: line 1 column 2 (char 1)"
}
```

### URL Not Found — `404 Not Found`

```json
// GET /nonexistent/
{
    "detail": "Not found."
}
```

---

## Response Field Reference

### City Object

| Field | Type | Description |
|-------|------|-------------|
| `id` | integer | Auto-generated primary key |
| `name` | string | City name |
| `country` | string | Country name |
| `latitude` | float | Geographic latitude |
| `longitude` | float | Geographic longitude |

### Weather Response

| Field | Type | Description |
|-------|------|-------------|
| `city` | string | City name |
| `country` | string | Country name |
| `temperature` | float | Current temperature in °C |
| `windspeed` | float | Current wind speed in km/h |
| `cached` | boolean | `true` if from DB cache (within 30 min), `false` if freshly fetched |

### AI Summary Response

| Field | Type | Description |
|-------|------|-------------|
| `summary` | string | Gemini-generated natural language summary |
| `cities` | array | Array of weather response objects for each city |

---

## Caching Behavior

- Weather data is cached in the database for **30 minutes**.
- First request for a city fetches live data → `cached: false`.
- Subsequent requests within 30 minutes return cached data → `cached: true`.
- After 30 minutes, fresh data is fetched and cached again.
- AI endpoints (`/ai/weather/` and `/ai/weather/summary/`) also use the same caching mechanism.
