from pydantic_settings import BaseSettings
from pydantic import Field, field_validator


class Settings(BaseSettings):
    bot_token: str
    admin_ids: str = ""

    @field_validator("admin_ids", mode="before")
    @classmethod
    def parse_admin_ids(cls, v):
        if isinstance(v, list):
            return ",".join(str(i) for i in v)
        return str(v)

    @property
    def admin_ids_list(self) -> list[int]:
        if not self.admin_ids:
            return []
        return [int(x.strip()) for x in self.admin_ids.split(",") if x.strip()]

    database_url: str = "sqlite+aiosqlite:///data/freelance_hunter.db"
    redis_url: str = ""

    ai_api_key: str = ""
    ai_base_url: str = "https://api.wellflow.dev/v1"
    ai_model: str = "claude-haiku-4.5"

    parse_interval_kwork: int = 120
    parse_interval_hh: int = 180
    parse_interval_fl: int = 180
    parse_interval_freelancehunt: int = 180
    parse_interval_habr: int = 300
    parse_interval_telegram: int = 120

    proxy_url: str = ""

    log_level: str = "INFO"

    min_budget: int = 1000
    max_budget: int = 500000

    hot_vacancy_threshold: int = 70

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
