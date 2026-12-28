"""Settings read from environment variables or backend-fastapi/.env."""
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="RYAN_",
        env_file=Path(__file__).resolve().parents[1] / ".env",
        extra="ignore",
    )

    env: str = "development"
    db_host: str = "127.0.0.1"
    db_port: int = 3306
    db_name: str = "ryan_store_api"
    db_user: str = "root"
    db_password: str = ""
    jwt_secret: str = ""
    jwt_expire_minutes: int = 30
    cors_origins: str = "http://localhost,http://127.0.0.1"
    cashier_max_discount_percent: str = "0"

    @property
    def database_url(self) -> URL:
        return URL.create(
            "mysql+pymysql",
            username=self.db_user,
            password=self.db_password,
            host=self.db_host,
            port=self.db_port,
            database=self.db_name,
            query={"charset": "utf8mb4"},
        )


settings = Settings()
