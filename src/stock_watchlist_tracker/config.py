from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from .hardcoded_settings import HARDCODED_FEISHU_SECRET, HARDCODED_FEISHU_WEBHOOK_URL


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    db_path: Path = Field(default=Path("data/watchlist.sqlite3"), alias="STOCK_TRACKER_DB_PATH")
    timezone: str = Field(default="Asia/Shanghai", alias="STOCK_TRACKER_TIMEZONE")
    feishu_webhook_url: str | None = Field(default=None, alias="FEISHU_WEBHOOK_URL")
    feishu_secret: str | None = Field(default=None, alias="FEISHU_SECRET")


def get_settings() -> Settings:
    settings = Settings()
    updates = {}
    if HARDCODED_FEISHU_WEBHOOK_URL:
        updates["feishu_webhook_url"] = HARDCODED_FEISHU_WEBHOOK_URL
    if HARDCODED_FEISHU_SECRET:
        updates["feishu_secret"] = HARDCODED_FEISHU_SECRET
    return settings.model_copy(update=updates) if updates else settings
