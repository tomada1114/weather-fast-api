import httpx
import pytest

from app.config import Settings
from app.routers.weather import get_openweather_service
from app.services.openweather import OpenWeatherService


def build_mock_transport(
    status_code: int, json_data: dict, *, expected_city: str
) -> httpx.MockTransport:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "GET"
        assert request.url.path.endswith("/weather")
        assert request.url.params["q"] == expected_city
        return httpx.Response(status_code, json=json_data)

    return httpx.MockTransport(handler)


def test_get_tokyo_weather_success(client):
    transport = build_mock_transport(
        200,
        {
            "name": "Tokyo",
            "main": {"temp": 21.5, "humidity": 55},
            "weather": [{"description": "晴れ"}],
        },
        expected_city="Tokyo",
    )
    service = OpenWeatherService(Settings(), transport=transport)
    client.app.dependency_overrides[get_openweather_service] = lambda: service

    response = client.get("/weather/tokyo")

    assert response.status_code == 200
    assert response.json() == {
        "city": "Tokyo",
        "temperature": 21.5,
        "weather_description": "晴れ",
        "humidity": 55,
    }


def test_get_osaka_weather_success(client):
    transport = build_mock_transport(
        200,
        {
            "name": "Osaka",
            "main": {"temp": 18.2, "humidity": 60},
            "weather": [{"description": "曇り"}],
        },
        expected_city="Osaka",
    )
    service = OpenWeatherService(Settings(), transport=transport)
    client.app.dependency_overrides[get_openweather_service] = lambda: service

    response = client.get("/weather/osaka")

    assert response.status_code == 200
    assert response.json() == {
        "city": "Osaka",
        "temperature": 18.2,
        "weather_description": "曇り",
        "humidity": 60,
    }


def test_get_unknown_city_returns_400(client):
    service = OpenWeatherService(Settings())
    client.app.dependency_overrides[get_openweather_service] = lambda: service

    response = client.get("/weather/nagoya")

    assert response.status_code == 400
    assert response.json()["detail"] == "Unsupported city: nagoya"


def test_get_tokyo_weather_external_error_is_propagated(client):
    transport = build_mock_transport(
        502,
        {"cod": 502, "message": "bad gateway"},
        expected_city="Tokyo",
    )
    service = OpenWeatherService(Settings(), transport=transport)
    client.app.dependency_overrides[get_openweather_service] = lambda: service

    with pytest.raises(httpx.HTTPStatusError) as exc_info:
        client.get("/weather/tokyo")

    assert "502" in str(exc_info.value)
