from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


def clean_text(value: Any) -> str:
    """
    Convert input to a clean stripped string.
    """
    if value is None:
        return ""
    return str(value).strip()


def safe_lower(value: Any) -> str:
    """
    Safely lowercase any value.
    """
    return clean_text(value).lower()


def to_bool(value: Any) -> bool:
    """
    Convert common text/numeric forms into boolean.
    """
    if isinstance(value, bool):
        return value

    value_str = safe_lower(value)
    return value_str in {"true", "1", "yes", "y"}


def utc_now_iso() -> str:
    """
    Return current UTC timestamp in ISO format.
    """
    return datetime.now(timezone.utc).isoformat()


def format_case_id(prefix: str, number: int) -> str:
    """
    Build consistent case IDs such as DC-0001.
    """
    return f"{clean_text(prefix).upper()}-{number:04d}"