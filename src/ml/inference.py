from __future__ import annotations

import pickle
from pathlib import Path

from src.services.preprocessing_service import preprocess_defect_cases
from src.utils.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

MODEL_FILE_NAME = "defect_classifier.pkl"


def get_model_path() -> Path:
    settings = get_settings()
    return settings.models_dir / MODEL_FILE_NAME


def load_classifier():
    """
    Load the saved classifier pipeline from disk.
    """
    model_path = get_model_path()

    if not model_path.exists():
        raise FileNotFoundError(
            f"Model file not found: {model_path}. Run training first."
        )

    with open(model_path, "rb") as f:
        model = pickle.load(f)

    logger.info("Loaded classifier model from %s", model_path)
    return model


def predict_defect_category_from_text(text: str) -> str:
    """
    Predict defect category from raw text.
    """
    model = load_classifier()
    prediction = model.predict([text])[0]
    return str(prediction)


def predict_defect_category_from_case_row(row_dict: dict) -> str:
    """
    Predict defect category from a raw case row by preprocessing its text first.
    """
    import pandas as pd

    df = pd.DataFrame([row_dict])
    processed_df = preprocess_defect_cases(df)
    text = processed_df.iloc[0]["combined_text_clean"]

    model = load_classifier()
    prediction = model.predict([text])[0]
    return str(prediction)