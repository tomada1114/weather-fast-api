from __future__ import annotations

from typing import Any, Final

import httpx

from app.config import Settings
from app.errors import CityNotFoundError, ExternalAPIError, UnknownCityError
from app.schemas.weather import WeatherResponse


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
        try:
            with httpx.Client(
                base_url=self._settings.openweathermap_base_url,
                timeout=self._settings.http_timeout_seconds,
                transport=self._transport,
            ) as client:
                response = client.get("/weather", params=params)
                response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            detail = self._build_error_detail(
                city=city,
                lang=lang,
                response=exc.response,
            )
            if exc.response.status_code == 404:
                raise CityNotFoundError(detail=detail) from exc
            raise ExternalAPIError(detail=detail) from exc
        except httpx.RequestError as exc:  # pragma: no cover - ネットワーク例外はモックが困難
            raise ExternalAPIError(
                message="外部APIへの接続に失敗しました。",
                detail={
                    "city": city,
                    "lang": lang,
                    "reason": str(exc),
                },
            ) from exc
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
            raise UnknownCityError(detail={"city_code": city_code}) from exc
        return self.fetch_current_weather(mapped_city)

    def fetch_tokyo_weather(self) -> WeatherResponse:
        """東京の天気を取得するヘルパー。"""

        return self.fetch_known_city_weather("tokyo")

    @staticmethod
    def _build_error_detail(
        *, city: str, lang: str, response: httpx.Response
    ) -> dict[str, Any]:
        try:
            body: Any = response.json()
        except ValueError:  # pragma: no cover - 想定外フォーマット
            body = {"text": response.text}
        return {
            "city": city,
            "lang": lang,
            "status_code": response.status_code,
            "response": body,
        }
