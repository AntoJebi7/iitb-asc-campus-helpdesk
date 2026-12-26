from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).parent.parent / ".env", extra="ignore"
    )

    frappe_url: str
    frappe_api_key: str
    frappe_api_secret: SecretStr
    # Frappe returns times without a zone. They are in the site's time zone.
    frappe_timezone: str = "Asia/Kolkata"


settings = Settings()
