from __future__ import annotations

from pathlib import Path

from src.services.file_service import load_csv
from src.utils.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


def get_demo_case_row(row_number: int = 0) -> dict:
    """
    Load one sample case row for demos.
    """
    settings = get_settings()
    file_path = settings.raw_data_dir / "defect_cases.csv"
    df = load_csv(file_path)

    if row_number < 0 or row_number >= len(df):
        raise IndexError(f"Invalid row_number: {row_number}")

    row_dict = df.iloc[row_number].to_dict()
    logger.info("Loaded demo case row_number=%s case_id=%s", row_number, row_dict.get("case_id"))
    return row_dict


def get_demo_case_ids(limit: int = 5) -> list[str]:
    """
    Return sample case IDs for demos/documentation.
    """
    settings = get_settings()
    file_path = settings.raw_data_dir / "defect_cases.csv"
    df = load_csv(file_path)

    if limit <= 0:
        return []

    case_ids = df["case_id"].head(limit).astype(str).tolist()
    logger.info("Loaded %s demo case ids.", len(case_ids))
    return case_ids


def write_demo_summary_file(output_name: str = "demo_case_ids.txt", limit: int = 5) -> Path:
    """
    Save a simple demo summary file listing sample case IDs.
    """
    settings = get_settings()
    settings.reports_dir.mkdir(parents=True, exist_ok=True)

    case_ids = get_demo_case_ids(limit=limit)
    output_path = settings.reports_dir / output_name

    output_path.write_text("\n".join(case_ids), encoding="utf-8")
    logger.info("Wrote demo summary file to %s", output_path)
    return output_path