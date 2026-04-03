from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.core.exceptions import DataLoadError
from src.utils.logger import get_logger

logger = get_logger(__name__)


def ensure_directory(path: Path) -> None:
    """
    Create a directory if it does not exist.
    """
    path.mkdir(parents=True, exist_ok=True)


def load_csv(file_path: str | Path) -> pd.DataFrame:
    """
    Load a CSV file into a pandas DataFrame.
    """
    path = Path(file_path)

    if not path.exists():
        raise DataLoadError(f"CSV file not found: {path}")

    try:
        df = pd.read_csv(path)
        logger.info("Loaded CSV file: %s | rows=%s cols=%s", path, df.shape[0], df.shape[1])
        return df
    except Exception as exc:
        raise DataLoadError(f"Failed to load CSV file: {path}") from exc


def save_csv(df: pd.DataFrame, file_path: str | Path, index: bool = False) -> None:
    """
    Save a DataFrame to CSV.
    """
    path = Path(file_path)
    ensure_directory(path.parent)

    try:
        df.to_csv(path, index=index)
        logger.info("Saved CSV file: %s | rows=%s cols=%s", path, df.shape[0], df.shape[1])
    except Exception as exc:
        raise DataLoadError(f"Failed to save CSV file: {path}") from exc