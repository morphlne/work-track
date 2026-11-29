from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class EmailRetryConfig(BaseSettings):
    enabled: bool = True
    poll_interval_seconds: int = 300
    per_email_delay_seconds: int = 5
    pause_after_failures_seconds: int = 1800
    max_failures_before_pause: int = 3
    max_age_hours: int = 48

    model_config = SettingsConfigDict(
        env_prefix="EMAIL_RETRY_WORKER_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


class Settings(BaseSettings):
    bot_token: str
    database_path: str = "data/worktrack.db"
    email_retry: EmailRetryConfig = Field(default_factory=EmailRetryConfig)
    api_cache_ttl_seconds: int = 43200
    default_latitude: float = 53.9006
    default_longitude: float = 27.5590
    default_city_name: str = "Минск"
    default_locale: str = "ru"
    healthcheck_port: int = Field(
        default=10000,
        validation_alias=AliasChoices("PORT", "HEALTHCHECK_PORT"),
    )

    email_provider: str = "smtp"
    gas_webhook_url: str = ""
    gas_secret_token: str = ""

    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 465
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_sender_email: str = ""
    lead_recipient_email: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


def load_settings() -> Settings:
    return Settings()
