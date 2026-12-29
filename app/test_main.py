from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "endpoints" in response.json()


def test_metrics_endpoint():
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "weather_requests_total" in response.text


@patch("main.httpx.get")
def test_weather_success(mock_get):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "current_weather": {
            "temperature": 22.5,
            "windspeed": 15.0,
            "time": "2026-12-28T21:00"
        }
    }
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    response = client.get("/weather")
    assert response.status_code == 200
    data = response.json()
    assert data["temperature_c"] == 22.5
    assert data["windspeed_kmh"] == 15.0