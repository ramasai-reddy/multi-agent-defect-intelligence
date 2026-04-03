from __future__ import annotations

import re
from typing import Any

import pandas as pd


_WHITESPACE_PATTERN = re.compile(r"\s+")
_NON_ALNUM_PATTERN = re.compile(r"[^a-zA-Z0-9\s]")


def clean_defect_text(value: Any) -> str:
    """
    Basic text normalization for defect-related text fields.
    """
    if value is None:
        return ""

    text = str(value).strip().lower()
    text = _NON_ALNUM_PATTERN.sub(" ", text)
    text = _WHITESPACE_PATTERN.sub(" ", text).strip()
    return text


def derive_defect_text(row: pd.Series) -> str:
    """
    Combine the main free-text columns into a single analysis field.
    """
    parts = [
        row.get("defect_description", ""),
        row.get("complaint_text", ""),
        row.get("return_reason", ""),
        row.get("inspection_notes", ""),
    ]

    return " | ".join(str(part).strip() for part in parts if str(part).strip())


def normalize_column_strings(df: pd.DataFrame) -> pd.DataFrame:
    """
    Strip surrounding whitespace from object columns and fill null text with empty strings.
    """
    normalized_df = df.copy()

    object_columns = normalized_df.select_dtypes(include=["object"]).columns.tolist()
    for col in object_columns:
        normalized_df[col] = normalized_df[col].fillna("").astype(str).str.strip()

    return normalized_df