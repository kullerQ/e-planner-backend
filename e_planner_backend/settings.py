import enum
from datetime import timedelta
from pathlib import Path
from tempfile import gettempdir

from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict
from yarl import URL

TEMP_DIR = Path(gettempdir())


class LogLevel(enum.StrEnum):
    """Possible log levels."""

    NOTSET = "NOTSET"
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    FATAL = "FATAL"


class AuthSettings(BaseModel):
    """Authentication configuration."""

    JWT_ALGORITHM: str
    JWT_SECRET_KEY: str
    JWT_EXPIRATION: timedelta = timedelta(days=7)

    SECURE_COOKIE: bool = True


class Settings(BaseSettings):
    """
    Application settings.

    These parameters can be configured
    with environment variables.
    """

    host: str = "127.0.0.1"
    port: int = 8000
    # quantity of workers for uvicorn
    workers_count: int = 1
    # Enable uvicorn reloading
    reload: bool = False

    # CORS Settings
    cors_origins: list[str] = []
    cors_origins_regex: str | None = None
    cors_headers: list[str] = []

    # Current environment
    environment: str = "dev"

    log_level: LogLevel = LogLevel.INFO
    # Variables for the database
    db_host: str = "localhost"
    db_port: int = 5432
    db_user: str = "e_planner_backend"
    db_pass: str = "e_planner_backend"  # noqa: S105
    db_base: str = "admin"
    db_echo: bool = False

    @property
    def db_url(self) -> URL:
        """
        Assemble database URL from settings.

        :return: database URL.
        """
        return URL.build(
            scheme="postgresql+asyncpg",
            host=self.db_host,
            port=self.db_port,
            user=self.db_user,
            password=self.db_pass,
            path=f"/{self.db_base}",
        )

    auth: AuthSettings

    allowed_avatar_extensions: frozenset[str] = frozenset(
        {"image/jpeg", "image/png", "image/webp", "image/gif"}
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="E_PLANNER_BACKEND_",
        env_nested_delimiter="__",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
