from fastapi import APIRouter, Depends

from app.config import Settings, get_settings
from app.schemas.weather import WeatherResponse
from app.services.openweather import OpenWeatherService

router = APIRouter(prefix="/weather", tags=["weather"])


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
