from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "FCM SLA Platform"
    environment: str = "development"
    database_url: str = "sqlite:///./fcm_sla.db"
    jwt_secret_key: str = "development-only-change-this-secret-key-please"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    cors_origins: str = "http://localhost:3000,http://localhost:8000"
    log_level: str = "INFO"
    sla_scheduler_enabled: bool = True
    sla_evaluation_interval_minutes: int = 5
    business_day_start_hour: int = 8
    business_day_end_hour: int = 17
    fcm_config_encryption_key: str | None = None
    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_username: str | None = None
    smtp_password: str | None = None
    smtp_from_email: str | None = None
    smtp_use_tls: bool = True
    fcm_db_connect_timeout_seconds: int = 10
    fcm_db_query_timeout_seconds: int = 30
    fcm_event_api_key: str | None = None

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False, extra="ignore")

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
