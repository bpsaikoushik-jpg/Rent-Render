"""Application configuration, loaded from environment variables."""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central app settings. Values are overridable via .env or env vars."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    env: str = "development"
    log_level: str = "INFO"
    max_upload_size_mb: int = 200
    cors_origins: str = "http://localhost:5173"

    # Storage directories (mounted as Docker volumes in production)
    base_dir: Path = Path(__file__).resolve().parents[2]
    datasets_dir: Path = base_dir / "datasets"
    saved_models_dir: Path = base_dir / "saved_models"
    reports_dir: Path = base_dir / "reports"
    charts_dir: Path = base_dir / "charts"
    exports_dir: Path = base_dir / "exports"
    logs_dir: Path = base_dir / "logs"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",")]

    def ensure_directories(self) -> None:
        for directory in (
            self.datasets_dir,
            self.saved_models_dir,
            self.reports_dir,
            self.charts_dir,
            self.exports_dir,
            self.logs_dir,
        ):
            directory.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    return Settings()
