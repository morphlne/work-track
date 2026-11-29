from typing import Optional
from dataclasses import dataclass
from datetime import date, datetime


@dataclass(frozen=True)
class TaskEntry:
    id: int
    tg_user_id: int
    title: str
    hours: float
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class CurrencyRate:
    code: str
    rate_byn: float
    scale: int
    stale_hours: Optional[int] = None


@dataclass(frozen=True)
class WeatherSnapshot:
    city: str
    temperature_c: float
    wind_speed_kmh: float
    stale_hours: Optional[int] = None


@dataclass(frozen=True)
class DailyBriefing:
    report_date: date
    tasks: list[TaskEntry]
    total_hours: float


@dataclass(frozen=True)
class LeadRequest:
    id: int
    tg_user_id: int
    description: str
    budget_usd: str
    contact: str
    created_at: datetime
