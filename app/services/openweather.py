from __future__ import annotations

import httpx

from typing import Final

from app.config import Settings
from app.schemas.weather import WeatherResponse


class UnknownCityError(ValueError):
    """サポート外の都市コードが指定された。"""


CITY_ALIAS_MAP: Final[dict[str, str]] = {
    "tokyo": "Tokyo",
    "osaka": "Osaka",
    "sapporo": "Sapporo",
    "nagoya": "Nagoya",
    "fukuoka": "Fukuoka",
}
SUPPORTED_CITY_CODES: Final[tuple[str, ...]] = tuple(CITY_ALIAS_MAP.keys())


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

    def fetch_known_city_weather(self, city_code: str) -> WeatherResponse:
        """事前に定義した都市コードに対応する天気を取得する。"""

        try:
            mapped_city = CITY_ALIAS_MAP[city_code.lower()]
        except KeyError as exc:  # pragma: no cover - defensive branch
            raise UnknownCityError(city_code) from exc
        return self.fetch_current_weather(mapped_city)

    def fetch_tokyo_weather(self) -> WeatherResponse:
        """東京の天気を取得するヘルパー。"""

        return self.fetch_known_city_weather("tokyo")
