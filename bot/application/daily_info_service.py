from bot.domain.interfaces import CurrencyProvider, WeatherProvider
from bot.localization.translator import Translator


class DailyInfoService:
    def __init__(
        self,
        currency_provider: CurrencyProvider,
        weather_provider: WeatherProvider,
        translator: Translator,
    ) -> None:
        self._currency_provider = currency_provider
        self._weather_provider = weather_provider
        self._translator = translator

    async def build_info_text(self) -> str:
        weather = await self._weather_provider.get_current_weather()
        currency_rate = await self._currency_provider.get_usd_rate()

        lines: list[str] = []

        if weather:
            weather_line = self._translator.get(
                "reports.weather_info",
                city=weather.city,
                temperature=weather.temperature_c,
                wind_speed=weather.wind_speed_kmh,
            )
            if weather.stale_hours is not None:
                weather_line += self._translator.get(
                    "reports.stale_suffix",
                    hours=weather.stale_hours,
                )
            lines.append(weather_line)
        else:
            lines.append(self._translator.get("reports.weather_unavailable"))

        if currency_rate:
            currency_line = self._translator.get(
                "reports.currency_info",
                code=currency_rate.code,
                rate=currency_rate.rate_byn,
            )
            if currency_rate.stale_hours is not None:
                currency_line += self._translator.get(
                    "reports.stale_suffix",
                    hours=currency_rate.stale_hours,
                )
            lines.append(currency_line)
        else:
            lines.append(self._translator.get("reports.currency_unavailable"))

        lines.append(self._translator.get("reports.rest_api_showcase"))
        return "\n".join(lines)
