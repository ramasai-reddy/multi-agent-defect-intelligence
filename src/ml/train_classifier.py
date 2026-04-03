from __future__ import annotations

import json
import pickle
from collections import Counter
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from src.services.training_data_service import (
    build_training_dataframe,
    get_training_features_and_target,
)
from src.utils.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

MODEL_FILE_NAME = "defect_classifier.pkl"
METRICS_FILE_NAME = "defect_classifier_metrics.json"


def _can_use_stratify(y) -> bool:
    """
    Stratified split requires every class to have at least 2 samples.
    """
    counts = Counter(y)
    return all(count >= 2 for count in counts.values())


def train_baseline_classifier() -> dict:
    """
    Train a baseline text classifier for defect category prediction.
    Falls back to a non-stratified split when class counts are too small.
    """
    df = build_training_dataframe()
    X, y = get_training_features_and_target(df)

    class_counts = Counter(y)
    use_stratify = _can_use_stratify(y)

    if len(df) < 4:
        raise ValueError(
            "Not enough rows to train the classifier. Add more sample cases first."
        )

    split_kwargs = {
        "test_size": 0.3,
        "random_state": 42,
    }

    if use_stratify:
        split_kwargs["stratify"] = y
        logger.info("Using stratified train/test split.")
    else:
        logger.warning(
            "Skipping stratified split because some classes have fewer than 2 samples. "
            "Class counts: %s",
            dict(class_counts),
        )

    X_train, X_test, y_train, y_test = train_test_split(X, y, **split_kwargs)

    pipeline = Pipeline(
        steps=[
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1)),
            ("clf", LogisticRegression(max_iter=1000, random_state=42)),
        ]
    )

    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)

    report = classification_report(y_test, y_pred, output_dict=True, zero_division=0)

    settings = get_settings()
    settings.models_dir.mkdir(parents=True, exist_ok=True)

    model_path = settings.models_dir / MODEL_FILE_NAME
    metrics_path = settings.models_dir / METRICS_FILE_NAME

    with open(model_path, "wb") as f:
        pickle.dump(pipeline, f)

    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    accuracy = report.get("accuracy", 0.0)

    logger.info(
        "Trained baseline classifier | model=%s | metrics=%s | accuracy=%.4f",
        model_path,
        metrics_path,
        accuracy,
    )

    return {
        "model_path": str(model_path),
        "metrics_path": str(metrics_path),
        "accuracy": accuracy,
        "classes": sorted(list(set(y))),
        "class_counts": dict(class_counts),
        "used_stratify": use_stratify,
        "train_rows": len(X_train),
        "test_rows": len(X_test),
    }


def load_metrics(metrics_path: str | Path) -> dict:
    """
    Load saved model metrics from JSON.
    """
    path = Path(metrics_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Metrics file not found: {path}. Run 'python run.py train-baseline' first."
        )

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)