import json
import logging
import time
from typing import Optional

import aiohttp

from bot.domain.entities import WeatherSnapshot
from bot.domain.interfaces import CacheStorage

logger = logging.getLogger(__name__)


class OpenMeteoClient:
    API_URL = "https://api.open-meteo.com/v1/forecast"

    def __init__(
        self,
        session: aiohttp.ClientSession,
        cache_storage: CacheStorage,
        latitude: float,
        longitude: float,
        city_name: str,
        cache_ttl_seconds: int = 7200,
    ) -> None:
        self._session = session
        self._cache_storage = cache_storage
        self._latitude = latitude
        self._longitude = longitude
        self._city_name = city_name
        self._cache_ttl_seconds = cache_ttl_seconds
        self._cache_key = f"weather_{latitude}_{longitude}"

    async def get_current_weather(self) -> Optional[WeatherSnapshot]:
        now_ts = int(time.time())
        cached_entry = await self._cache_storage.get_entry(self._cache_key)

        if cached_entry is not None:
            cached_payload, expires_at = cached_entry
            if expires_at > now_ts:
                data = json.loads(cached_payload)
                return WeatherSnapshot(
                    city=data["city"],
                    temperature_c=float(data["temperature_c"]),
                    wind_speed_kmh=float(data["wind_speed_kmh"]),
                )

        params = {
            "latitude": self._latitude,
            "longitude": self._longitude,
            "current": "temperature_2m,wind_speed_10m",
            "timezone": "auto",
        }

        try:
            async with self._session.get(
                self.API_URL,
                params=params,
                timeout=aiohttp.ClientTimeout(total=8),
            ) as response:
                response.raise_for_status()
                raw = await response.json()

            current = raw["current"]
            snapshot = WeatherSnapshot(
                city=self._city_name,
                temperature_c=round(float(current["temperature_2m"]), 1),
                wind_speed_kmh=round(float(current["wind_speed_10m"]), 1),
            )
            await self._cache_storage.set(
                key=self._cache_key,
                payload=json.dumps(
                    {
                        "city": snapshot.city,
                        "temperature_c": snapshot.temperature_c,
                        "wind_speed_kmh": snapshot.wind_speed_kmh,
                    }
                ),
                ttl_seconds=self._cache_ttl_seconds,
            )
            return snapshot
        except Exception as exc:
            logger.warning("Failed to fetch Open-Meteo weather: %s", exc)
            if cached_entry is not None:
                cached_payload, expires_at = cached_entry
                data = json.loads(cached_payload)
                saved_at = expires_at - self._cache_ttl_seconds
                stale_hours = max(1, (now_ts - saved_at) // 3600)
                return WeatherSnapshot(
                    city=data["city"],
                    temperature_c=float(data["temperature_c"]),
                    wind_speed_kmh=float(data["wind_speed_kmh"]),
                    stale_hours=stale_hours,
                )
            return None
