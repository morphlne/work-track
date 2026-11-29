from datetime import date, datetime
from typing import Optional, Protocol

from bot.domain.entities import CurrencyRate, LeadRequest, TaskEntry, WeatherSnapshot


class TaskRepository(Protocol):
    async def initialize(self) -> None: ...

    async def add_task(
        self,
        tg_user_id: int,
        title: str,
        hours: float,
        created_at: datetime,
        task_id: int | None = None,
    ) -> TaskEntry: ...

    async def get_tasks_for_date(
        self,
        tg_user_id: int,
        target_date: date,
    ) -> list[TaskEntry]: ...


class UserRepository(Protocol):
    async def upsert_user(self, tg_user_id: int, name: str, username: Optional[str] = None) -> None:
        ...

    async def initialize(self) -> None: ...

    async def get_email(self, tg_user_id: int) -> Optional[str]: ...

    async def save_email(self, tg_user_id: int, email: str) -> None: ...


class LeadRepository(Protocol):
    async def initialize(self) -> None: ...

    async def add_lead(
        self,
        tg_user_id: int,
        description: str,
        budget_usd: str,
        contact: str,
        created_at: datetime,
    ) -> LeadRequest: ...


class CacheStorage(Protocol):
    async def initialize(self) -> None: ...

    async def get(self, key: str) -> Optional[str]: ...

    async def get_entry(self, key: str) -> Optional[tuple[str, int]]: ...

    async def set(self, key: str, value: str, ttl_seconds: int) -> None: ...


class CurrencyProvider(Protocol):
    async def get_usd_rate(self) -> Optional[CurrencyRate]: ...


class WeatherProvider(Protocol):
    async def get_current_weather(self) -> Optional[WeatherSnapshot]: ...


class EmailDispatcher(Protocol):
    async def send_report(
        self,
        recipient_email: str,
        subject: str,
        body: str,
    ) -> None: ...


class EmailRepository(Protocol):
    async def initialize(self) -> None: ...

    async def save_delivery_result(
        self,
        tg_user_id: Optional[int],
        recipient_email: str,
        subject: str,
        body: str,
        status: str,
    ) -> int: ...

    async def cancel_expired_emails(self, max_age_hours: int = 48) -> int: ...

    async def get_pending_failed_emails(
        self,
        max_age_hours: int = 48,
        limit: int = 20,
    ) -> list[tuple[int, str, str, str]]: ...

    async def mark_sent(self, email_id: int) -> None: ...

    async def mark_failed_attempt(self, email_id: int) -> None: ...
