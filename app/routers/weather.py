from fastapi import APIRouter, Depends, HTTPException, Path

from app.config import Settings, get_settings
from app.schemas.weather import WeatherResponse
from app.services.openweather import (
    OpenWeatherService,
    SUPPORTED_CITY_CODES,
    UnknownCityError,
)

router = APIRouter(prefix="/weather", tags=["weather"])

SUPPORTED_CITY_CODES_TEXT = ", ".join(SUPPORTED_CITY_CODES)


def get_openweather_service(
    settings: Settings = Depends(get_settings),
) -> OpenWeatherService:
    return OpenWeatherService(settings)


@router.get("/tokyo", response_model=WeatherResponse)
def get_tokyo_weather(
    service: OpenWeatherService = Depends(get_openweather_service),
) -> WeatherResponse:
    """東京の現在の天気を返す。"""

    return service.fetch_tokyo_weather()


@router.get("/{city}", response_model=WeatherResponse)
def get_weather_by_city(
    city: str = Path(
        ...,
        description=f"サポートされている都市コード: {SUPPORTED_CITY_CODES_TEXT}",
        examples={
            "tokyo": {
                "summary": "Tokyo",
                "value": "tokyo",
            }
        },
    ),
    service: OpenWeatherService = Depends(get_openweather_service),
) -> WeatherResponse:
    """事前に許可された都市コード（tokyo/osaka/sapporo/nagoya/fukuoka）の天気を返す。"""

    try:
        return service.fetch_known_city_weather(city)
    except UnknownCityError as exc:
        raise HTTPException(status_code=400, detail=f"Unsupported city: {city}") from exc
