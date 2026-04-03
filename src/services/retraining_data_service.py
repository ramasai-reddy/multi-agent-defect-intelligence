from __future__ import annotations

import pandas as pd

from src.services.feedback_service import load_feedback_records
from src.services.training_data_service import build_training_dataframe
from src.utils.logger import get_logger

logger = get_logger(__name__)


def build_retraining_dataframe() -> pd.DataFrame:
    """
    Merge original weak labels with human feedback overrides.
    """
    base_df = build_training_dataframe()
    feedback_records = load_feedback_records()

    if not feedback_records:
        logger.info("No feedback records found. Using base training data.")
        return base_df

    feedback_df = pd.DataFrame(feedback_records)

    # Merge on case_id
    merged_df = base_df.merge(
        feedback_df,
        how="left",
        left_on="case_id",
        right_on="case_id",
    )

    # Apply corrected labels if available
    merged_df["target_defect_category"] = merged_df.apply(
        lambda row: row["corrected_category"]
        if row.get("corrected_category")
        else row["target_defect_category"],
        axis=1,
    )

    logger.info(
        "Built retraining dataset | base_rows=%s feedback_rows=%s",
        len(base_df),
        len(feedback_records),
    )

    return merged_df