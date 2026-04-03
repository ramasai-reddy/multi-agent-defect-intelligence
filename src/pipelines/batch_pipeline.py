from __future__ import annotations

from pathlib import Path

from src.services.preprocessing_service import run_preprocessing_pipeline
from src.utils.logger import get_logger

logger = get_logger(__name__)


def run_batch_preprocessing() -> Path:
    """
    Run the batch preprocessing pipeline and return the saved file path.
    """
    logger.info("Starting batch preprocessing pipeline.")
    output_path = run_preprocessing_pipeline()
    logger.info("Finished batch preprocessing pipeline.")
    return output_path