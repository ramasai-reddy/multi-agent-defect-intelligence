from __future__ import annotations

from pathlib import Path

from src.utils.config import get_settings


def get_project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def get_data_dir() -> Path:
    return get_settings().data_dir


def get_raw_data_dir() -> Path:
    return get_settings().raw_data_dir


def get_processed_data_dir() -> Path:
    return get_settings().processed_data_dir


def get_knowledge_base_dir() -> Path:
    return get_settings().knowledge_base_dir


def get_reports_dir() -> Path:
    return get_settings().reports_dir


def get_models_dir() -> Path:
    return get_settings().models_dir


def get_vectorstore_dir() -> Path:
    return get_settings().vectorstore_dir