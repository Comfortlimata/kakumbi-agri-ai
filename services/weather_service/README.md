# Kakumbi Weather Service (Open-Meteo demo)

Quick start (local development):

1. Copy env file:
   cp .env.example .env

Quick explanation and next steps

What this gives you: a production-ish, async FastAPI service you can run immediately and extend. It supports optional Redis caching (if you set REDIS_URL and add a Redis service), and an alert test endpoint to build alerting logic on.
To run locally now:
Save the files into the folder structure exactly as named.
(Optional) create services/weather_service/.env from .env.example.
Run:

docker-compose build
docker-compose up

Test:

curl http://localhost:8080/health
curl "http://localhost:8080/weather/location?lat=-13.5306&lon=27.8493"
curl "http://localhost:8080/weather/user/demo_user"
curl -X POST -H "Content-Type: application/json" -d '{"user_id":"demo_user"}' http://localhost:8080/alerts/test

Suggested immediate improvements (quick wins)

Add a Streamlit UI that calls /weather/user/{user_id} and displays results (I can provide a ready file).
Add Redis in docker-compose to persist cache across restarts.
Add another provider adapter (OpenWeatherMap) and implement simple ensemble weighting + calibration later.
Add Prometheus metrics endpoint and Sentry for monitoring (student pack offers can help).

