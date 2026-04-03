from __future__ import annotations

from typing import Tuple

import pandas as pd

from src.services.preprocessing_service import (
    load_raw_defect_cases,
    preprocess_defect_cases,
)
from src.utils.logger import get_logger

logger = get_logger(__name__)


KEYWORD_CATEGORY_RULES: list[tuple[list[str], str]] = [
    (["expired", "expiry", "best before"], "expiry_issue"),
    (["label", "tag", "barcode"], "labeling_error"),
    (["missing", "accessory", "missing item"], "missing_item"),
    (["wrong color", "wrong item", "received wrong"], "wrong_item"),
    (["shipment", "transit", "pallet", "carton crushed"], "transit_damage"),
    (["cracked", "chipped", "dented", "broken"], "physical_damage"),
    (["battery", "assembly", "seal ring", "misaligned", "not closing"], "manufacturing_issue"),
    (["packaging", "seal weak", "torn"], "packaging_defect"),
    (["stitching", "cosmetic", "unraveling"], "cosmetic_issue"),
]


def infer_defect_category(text: str) -> str:
    """
    Create a weak training label from defect text using simple keyword rules.
    This is a placeholder until you have real labeled data.
    """
    normalized_text = str(text).lower()

    for keywords, category in KEYWORD_CATEGORY_RULES:
        if any(keyword in normalized_text for keyword in keywords):
            return category

    return "unknown"


def build_training_dataframe() -> pd.DataFrame:
    """
    Load raw defect data, preprocess it, and add a weakly supervised label column.
    """
    raw_df = load_raw_defect_cases()
    processed_df = preprocess_defect_cases(raw_df)

    processed_df["target_defect_category"] = processed_df["combined_text_clean"].apply(
        infer_defect_category
    )

    logger.info(
        "Built training dataframe | rows=%s cols=%s",
        processed_df.shape[0],
        processed_df.shape[1],
    )

    return processed_df


def get_training_features_and_target(
    df: pd.DataFrame,
) -> Tuple[pd.Series, pd.Series]:
    """
    Return text feature column X and target label y.
    """
    X = df["combined_text_clean"].fillna("")
    y = df["target_defect_category"].fillna("unknown")

    logger.info("Prepared training features and target | rows=%s", len(df))
    return X, y