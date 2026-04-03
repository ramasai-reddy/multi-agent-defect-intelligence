from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.services.file_service import load_csv, save_csv
from src.utils.config import get_settings
from src.utils.logger import get_logger
from src.utils.text_cleaning import (
    clean_defect_text,
    derive_defect_text,
    normalize_column_strings,
)

logger = get_logger(__name__)


RAW_DEFECT_FILE = "defect_cases.csv"
PROCESSED_DEFECT_FILE = "defect_cases_processed.csv"


def load_raw_defect_cases() -> pd.DataFrame:
    """
    Load raw defect case data from the raw data folder.
    """
    settings = get_settings()
    file_path = settings.raw_data_dir / RAW_DEFECT_FILE
    return load_csv(file_path)


def preprocess_defect_cases(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply core preprocessing steps to raw defect case data.
    """
    processed_df = df.copy()

    processed_df = normalize_column_strings(processed_df)

    processed_df["combined_text"] = processed_df.apply(derive_defect_text, axis=1)
    processed_df["combined_text_clean"] = processed_df["combined_text"].apply(clean_defect_text)

    processed_df["defect_description_clean"] = processed_df["defect_description"].apply(clean_defect_text)
    processed_df["complaint_text_clean"] = processed_df["complaint_text"].apply(clean_defect_text)
    processed_df["return_reason_clean"] = processed_df["return_reason"].apply(clean_defect_text)
    processed_df["inspection_notes_clean"] = processed_df["inspection_notes"].apply(clean_defect_text)

    processed_df["quantity_affected"] = pd.to_numeric(
        processed_df["quantity_affected"], errors="coerce"
    ).fillna(0).astype(int)

    processed_df["unit_cost"] = pd.to_numeric(
        processed_df["unit_cost"], errors="coerce"
    ).fillna(0.0)

    processed_df["defect_date"] = pd.to_datetime(
        processed_df["defect_date"], errors="coerce"
    )

    processed_df["defect_year"] = processed_df["defect_date"].dt.year
    processed_df["defect_month"] = processed_df["defect_date"].dt.month
    processed_df["defect_day"] = processed_df["defect_date"].dt.day

    processed_df["is_high_quantity"] = processed_df["quantity_affected"] >= 10
    processed_df["is_high_unit_cost"] = processed_df["unit_cost"] >= 30

    processed_df["text_length"] = processed_df["combined_text_clean"].str.len()
    processed_df["word_count"] = processed_df["combined_text_clean"].str.split().str.len()

    logger.info(
        "Preprocessed defect cases | rows=%s cols=%s",
        processed_df.shape[0],
        processed_df.shape[1],
    )

    return processed_df


def save_processed_defect_cases(df: pd.DataFrame, file_name: str = PROCESSED_DEFECT_FILE) -> Path:
    """
    Save processed defect cases to the processed data folder.
    """
    settings = get_settings()
    output_path = settings.processed_data_dir / file_name
    save_csv(df, output_path, index=False)
    return output_path


def run_preprocessing_pipeline() -> Path:
    """
    End-to-end preprocessing pipeline for raw defect data.
    """
    raw_df = load_raw_defect_cases()
    processed_df = preprocess_defect_cases(raw_df)
    output_path = save_processed_defect_cases(processed_df)

    logger.info("Completed preprocessing pipeline | output=%s", output_path)
    return output_path