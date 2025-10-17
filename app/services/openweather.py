from __future__ import annotations

import httpx

from app.config import Settings
from app.schemas.weather import WeatherResponse


class OpenWeatherService:
    """OpenWeatherMapから天気情報を取得するサービス。"""

    def __init__(
        self,
        settings: Settings,
        *,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._settings = settings
        self._transport = transport

    def fetch_current_weather(self, city: str, *, lang: str = "ja") -> WeatherResponse:
        """指定都市の現在の天気を取得してレスポンスモデルに変換する。"""

        params = {
            "q": city,
            "units": "metric",
            "lang": lang,
            "appid": self._settings.openweathermap_api_key,
        }
        with httpx.Client(
            base_url=self._settings.openweathermap_base_url,
            timeout=self._settings.http_timeout_seconds,
            transport=self._transport,
        ) as client:
            response = client.get("/weather", params=params)
            response.raise_for_status()
        payload = response.json()
        return WeatherResponse(
            city=payload["name"],
            temperature=payload["main"]["temp"],
            weather_description=payload["weather"][0]["description"],
            humidity=payload["main"]["humidity"],
        )

    def fetch_tokyo_weather(self) -> WeatherResponse:
        """東京の天気を取得するヘルパー。"""

        return self.fetch_current_weather("Tokyo")
