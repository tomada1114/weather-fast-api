from pydantic import BaseModel


class WeatherResponse(BaseModel):
    """現在の天気レスポンス。"""

    city: str
    temperature: float
    weather_description: str
    humidity: int
