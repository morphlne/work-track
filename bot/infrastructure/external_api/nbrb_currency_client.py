import json
import logging
import time
from typing import Optional

import aiohttp

from bot.domain.entities import CurrencyRate
from bot.domain.interfaces import CacheStorage

logger = logging.getLogger(__name__)


class NbrbCurrencyClient:
    API_URL = "https://api.nbrb.by/exrates/rates/USD?parammode=2"
    CACHE_KEY = "nbrb_usd_rate"

    def __init__(
        self,
        session: aiohttp.ClientSession,
        cache_storage: CacheStorage,
        cache_ttl_seconds: int = 7200,
    ) -> None:
        self._session = session
        self._cache_storage = cache_storage
        self._cache_ttl_seconds = cache_ttl_seconds

    async def get_usd_rate(self) -> Optional[CurrencyRate]:
        now_ts = int(time.time())
        cached_entry = await self._cache_storage.get_entry(self.CACHE_KEY)

        if cached_entry is not None:
            cached_payload, expires_at = cached_entry
            if expires_at > now_ts:
                data = json.loads(cached_payload)
                return CurrencyRate(
                    code=data["code"],
                    rate_byn=float(data["rate_byn"]),
                    scale=int(data["scale"]),
                )

        try:
            async with self._session.get(
                self.API_URL,
                timeout=aiohttp.ClientTimeout(total=8),
            ) as response:
                response.raise_for_status()
                raw = await response.json()

            rate = CurrencyRate(
                code=str(raw["Cur_Abbreviation"]),
                rate_byn=round(float(raw["Cur_OfficialRate"]), 4),
                scale=int(raw["Cur_Scale"]),
            )
            await self._cache_storage.set(
                key=self.CACHE_KEY,
                payload=json.dumps(
                    {
                        "code": rate.code,
                        "rate_byn": rate.rate_byn,
                        "scale": rate.scale,
                    }
                ),
                ttl_seconds=self._cache_ttl_seconds,
            )
            return rate
        except Exception as exc:
            logger.warning("Failed to fetch NBRB currency rate: %s", exc)
            if cached_entry is not None:
                cached_payload, expires_at = cached_entry
                data = json.loads(cached_payload)
                saved_at = expires_at - self._cache_ttl_seconds
                stale_hours = max(1, (now_ts - saved_at) // 3600)
                return CurrencyRate(
                    code=data["code"],
                    rate_byn=float(data["rate_byn"]),
                    scale=int(data["scale"]),
                    stale_hours=stale_hours,
                )
            return None
