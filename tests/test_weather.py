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


@pytest.mark.parametrize(
    (
        "city_code",
        "api_city",
        "temperature",
        "humidity",
        "description",
    ),
    [
        ("tokyo", "Tokyo", 21.5, 55, "晴れ"),
        ("osaka", "Osaka", 18.2, 60, "曇り"),
        ("sapporo", "Sapporo", -2.3, 70, "雪"),
        ("nagoya", "Nagoya", 16.0, 65, "薄曇り"),
        ("fukuoka", "Fukuoka", 19.8, 68, "雨"),
    ],
)
def test_get_supported_city_weather_success(
    client,
    city_code,
    api_city,
    temperature,
    humidity,
    description,
):
    payload = {
        "name": api_city,
        "main": {"temp": temperature, "humidity": humidity},
        "weather": [{"description": description}],
    }
    transport = build_mock_transport(
        200,
        payload,
        expected_city=api_city,
    )
    service = OpenWeatherService(Settings(), transport=transport)
    client.app.dependency_overrides[get_openweather_service] = lambda: service

    response = client.get(f"/weather/{city_code}")

    assert response.status_code == 200
    assert response.json() == {
        "city": api_city,
        "temperature": temperature,
        "weather_description": description,
        "humidity": humidity,
    }


def test_get_unknown_city_returns_400(client):
    service = OpenWeatherService(Settings())
    client.app.dependency_overrides[get_openweather_service] = lambda: service

    response = client.get("/weather/kyoto")

    assert response.status_code == 400
    assert response.json()["detail"] == "Unsupported city: kyoto"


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
