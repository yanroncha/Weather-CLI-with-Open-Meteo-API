"""Open-Meteo API を使った都市の天気取得モジュール。

都市名をジオコーディング API で緯度経度に変換し、予報 API から
現在の気温・天気を取得する。
"""

from __future__ import annotations

from dataclasses import dataclass

import requests

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
REQUEST_TIMEOUT = 10.0

# WMO weather interpretation codes -> 説明文。
WEATHER_CODES: dict[int, str] = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snow fall",
    73: "Moderate snow fall",
    75: "Heavy snow fall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


class WeatherError(Exception):
    """天気取得処理の基底例外。"""


class CityNotFoundError(WeatherError):
    """指定した都市名がジオコーディングで見つからなかった場合に送出される。"""


class WeatherAPIError(WeatherError):
    """API への通信失敗、または予期しないレスポンス形式の場合に送出される。"""


@dataclass(frozen=True)
class Location:
    """ジオコーディング結果の都市情報。"""

    name: str
    country: str
    latitude: float
    longitude: float


@dataclass(frozen=True)
class CurrentWeather:
    """予報 API から取得した現在の天気。"""

    temperature_c: float
    weather_code: int
    description: str


def geocode_city(name: str) -> Location:
    """都市名を緯度経度に変換する。

    Args:
        name: 検索する都市名（例: "Tokyo"）。

    Returns:
        最も一致した都市の :class:`Location`。

    Raises:
        CityNotFoundError: 該当する都市が見つからなかった場合。
        WeatherAPIError: 通信に失敗、またはレスポンス形式が不正な場合。
    """
    params = {"name": name, "count": 1, "language": "en", "format": "json"}
    try:
        response = requests.get(
            GEOCODING_URL, params=params, timeout=REQUEST_TIMEOUT
        )
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        raise WeatherAPIError(
            f"ジオコーディング API への通信に失敗しました: {exc}"
        ) from exc
    except ValueError as exc:
        raise WeatherAPIError(
            "ジオコーディング API のレスポンスが JSON として解釈できません。"
        ) from exc

    results = payload.get("results")
    if not results:
        raise CityNotFoundError(f"都市が見つかりませんでした: {name!r}")

    top = results[0]
    try:
        return Location(
            name=top["name"],
            country=top.get("country", ""),
            latitude=float(top["latitude"]),
            longitude=float(top["longitude"]),
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise WeatherAPIError(
            f"ジオコーディング結果の形式が不正です: {exc}"
        ) from exc


def fetch_current_weather(latitude: float, longitude: float) -> CurrentWeather:
    """緯度経度から現在の気温と天気を取得する。

    Args:
        latitude: 緯度。
        longitude: 経度。

    Returns:
        現在の :class:`CurrentWeather`。

    Raises:
        WeatherAPIError: 通信に失敗、またはレスポンス形式が不正な場合。
    """
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,weather_code",
    }
    try:
        response = requests.get(
            FORECAST_URL, params=params, timeout=REQUEST_TIMEOUT
        )
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        raise WeatherAPIError(
            f"予報 API への通信に失敗しました: {exc}"
        ) from exc
    except ValueError as exc:
        raise WeatherAPIError(
            "予報 API のレスポンスが JSON として解釈できません。"
        ) from exc

    current = payload.get("current")
    if not isinstance(current, dict):
        raise WeatherAPIError("予報 API のレスポンスに current が含まれません。")

    try:
        temperature = float(current["temperature_2m"])
        weather_code = int(current["weather_code"])
    except (KeyError, TypeError, ValueError) as exc:
        raise WeatherAPIError(
            f"予報レスポンスの形式が不正です: {exc}"
        ) from exc

    description = WEATHER_CODES.get(weather_code, "Unknown")
    return CurrentWeather(
        temperature_c=temperature,
        weather_code=weather_code,
        description=description,
    )


def get_city_weather(name: str) -> tuple[Location, CurrentWeather]:
    """都市名から位置情報と現在の天気をまとめて取得する。

    Args:
        name: 検索する都市名。

    Returns:
        ``(Location, CurrentWeather)`` のタプル。

    Raises:
        CityNotFoundError: 該当する都市が見つからなかった場合。
        WeatherAPIError: 通信に失敗、またはレスポンス形式が不正な場合。
    """
    location = geocode_city(name)
    weather = fetch_current_weather(location.latitude, location.longitude)
    return location, weather
