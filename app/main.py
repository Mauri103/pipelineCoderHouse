import time
import os
import httpx
from fastapi import FastAPI, HTTPException, Response
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST

app = FastAPI(title="Weather Metrics API", version="1.0.0")

# Configuración de la ciudad (por defecto Montevideo, configurable por variables de entorno)
CITY_NAME = os.getenv("CITY_NAME", "Montevideo")
LAT = os.getenv("CITY_LAT", "-34.9011")
LON = os.getenv("CITY_LON", "-56.1645")
WEATHER_API_URL = os.getenv("WEATHER_API_URL", "https://api.open-meteo.com/v1/forecast")

# Métricas de Prometheus
REQUEST_COUNT = Counter(
    "weather_requests_total",
    "Total de peticiones a los endpoints",
    ["endpoint", "status"]
)
REQUEST_LATENCY = Histogram(
    "weather_request_duration_seconds",
    "Tiempo de respuesta de las peticiones",
    ["endpoint"]
)
CURRENT_TEMP = Gauge(
    "weather_temperature_celsius",
    "Última temperatura registrada en grados Celsius",
    ["city"]
)
CURRENT_WIND = Gauge(
    "weather_windspeed_kmh",
    "Última velocidad del viento registrada en km/h",
    ["city"]
)


@app.get("/")
def root():
    REQUEST_COUNT.labels(endpoint="/", status="200").inc()
    return {"message": f"API de clima funcionando para {CITY_NAME}", "endpoints": ["/weather", "/health", "/metrics"]}


@app.get("/health")
def health_check():
    """Endpoint para liveness y readiness probes en Kubernetes."""
    return {"status": "healthy"}


@app.get("/weather")
def get_weather():
    """Consulta el clima actual y actualiza las métricas de Prometheus."""
    start_time = time.time()
    params = {
        "latitude": LAT,
        "longitude": LON,
        "current_weather": "true"
    }
    try:
        response = httpx.get(WEATHER_API_URL, params=params, timeout=5.0)
        response.raise_for_status()
        data = response.json()
        current = data.get("current_weather", {})

        temp = current.get("temperature")
        wind = current.get("windspeed")

        if temp is not None:
            CURRENT_TEMP.labels(city=CITY_NAME).set(temp)
        if wind is not None:
            CURRENT_WIND.labels(city=CITY_NAME).set(wind)

        REQUEST_COUNT.labels(endpoint="/weather", status="200").inc()
        return {
            "city": CITY_NAME,
            "temperature_c": temp,
            "windspeed_kmh": wind,
            "time": current.get("time")
        }
    except Exception as e:
        REQUEST_COUNT.labels(endpoint="/weather", status="500").inc()
        raise HTTPException(status_code=503, detail=f"Error al consultar proveedor de clima: {str(e)}")
    finally:
        REQUEST_LATENCY.labels(endpoint="/weather").observe(time.time() - start_time)


@app.get("/metrics")
def metrics():
    """Endpoint que Prometheus va a scrapear."""
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)