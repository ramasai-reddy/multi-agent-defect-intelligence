from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


@dataclass(slots=True)
class Settings:
    app_env: str
    log_level: str
    data_dir: Path
    raw_data_dir: Path
    processed_data_dir: Path
    knowledge_base_dir: Path
    reports_dir: Path
    models_dir: Path
    vectorstore_dir: Path
    default_timezone: str

    def as_dict(self) -> dict:
        return {
            "app_env": self.app_env,
            "log_level": self.log_level,
            "data_dir": str(self.data_dir),
            "raw_data_dir": str(self.raw_data_dir),
            "processed_data_dir": str(self.processed_data_dir),
            "knowledge_base_dir": str(self.knowledge_base_dir),
            "reports_dir": str(self.reports_dir),
            "models_dir": str(self.models_dir),
            "vectorstore_dir": str(self.vectorstore_dir),
            "default_timezone": self.default_timezone,
        }


def _get_env(name: str, default: str) -> str:
    value = os.getenv(name, default).strip()
    return value if value else default


def get_settings() -> Settings:
    project_root = Path(__file__).resolve().parents[2]

    data_dir = project_root / _get_env("DATA_DIR", "data")
    raw_data_dir = project_root / _get_env("RAW_DATA_DIR", "data/raw")
    processed_data_dir = project_root / _get_env("PROCESSED_DATA_DIR", "data/processed")
    knowledge_base_dir = project_root / _get_env("KNOWLEDGE_BASE_DIR", "data/knowledge_base")
    reports_dir = project_root / _get_env("REPORTS_DIR", "reports")
    models_dir = project_root / _get_env("MODELS_DIR", "models")
    vectorstore_dir = project_root / _get_env("VECTORSTORE_DIR", "vectorstore")

    return Settings(
        app_env=_get_env("APP_ENV", "dev"),
        log_level=_get_env("LOG_LEVEL", "INFO").upper(),
        data_dir=data_dir,
        raw_data_dir=raw_data_dir,
        processed_data_dir=processed_data_dir,
        knowledge_base_dir=knowledge_base_dir,
        reports_dir=reports_dir,
        models_dir=models_dir,
        vectorstore_dir=vectorstore_dir,
        default_timezone=_get_env("DEFAULT_TIMEZONE", "America/New_York"),
    )


def ensure_directories(settings: Settings) -> None:
    directories = [
        settings.data_dir,
        settings.raw_data_dir,
        settings.processed_data_dir,
        settings.knowledge_base_dir,
        settings.reports_dir,
        settings.models_dir,
        settings.vectorstore_dir,
    ]

    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)