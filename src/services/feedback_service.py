from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path
from typing import Any

from src.utils.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

FEEDBACK_FILE_NAME = "feedback_records.csv"


def _get_feedback_file_path() -> Path:
    settings = get_settings()
    feedback_dir = settings.data_dir / "feedback"
    feedback_dir.mkdir(parents=True, exist_ok=True)
    return feedback_dir / FEEDBACK_FILE_NAME


def record_feedback(
    case_id: str,
    corrected_category: str | None = None,
    corrected_severity: str | None = None,
    corrected_root_cause: str | None = None,
    notes: str | None = None,
) -> Path:
    """
    Append feedback record to CSV.
    """
    file_path = _get_feedback_file_path()
    is_new_file = not file_path.exists()

    row = {
        "timestamp": datetime.utcnow().isoformat(),
        "case_id": case_id,
        "corrected_category": corrected_category or "",
        "corrected_severity": corrected_severity or "",
        "corrected_root_cause": corrected_root_cause or "",
        "notes": notes or "",
    }

    with open(file_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "timestamp",
                "case_id",
                "corrected_category",
                "corrected_severity",
                "corrected_root_cause",
                "notes",
            ],
        )
        if is_new_file:
            writer.writeheader()
        writer.writerow(row)

    logger.info("Recorded feedback for case_id=%s", case_id)
    return file_path


def load_feedback_records() -> list[dict[str, Any]]:
    """
    Load feedback records from CSV.
    """
    file_path = _get_feedback_file_path()
    if not file_path.exists():
        return []

    records: list[dict[str, Any]] = []
    with open(file_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            records.append(row)

    logger.info("Loaded %s feedback records.", len(records))
    return records