from __future__ import annotations

import json
import pickle
from collections import Counter

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from src.services.retraining_data_service import build_retraining_dataframe
from src.utils.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

MODEL_FILE_NAME = "defect_classifier_retrained.pkl"
METRICS_FILE_NAME = "defect_classifier_retrained_metrics.json"


def run_retraining_pipeline() -> dict:
    """
    Train classifier using feedback-enhanced dataset.
    Handles small/imbalanced datasets safely.
    """
    df = build_retraining_dataframe()

    X = df["combined_text_clean"].fillna("")
    y = df["target_defect_category"].fillna("unknown")

    class_counts = Counter(y)
    unique_classes = sorted(class_counts.keys())

    if len(unique_classes) < 2:
        message = (
            "Retraining skipped: need at least 2 target classes, "
            f"but found {len(unique_classes)} class: {unique_classes}"
        )
        logger.warning(message)
        return {
            "status": "skipped",
            "reason": message,
            "class_counts": dict(class_counts),
            "train_rows": 0,
            "test_rows": 0,
        }

    # Use stratify only when every class has at least 2 samples
    use_stratify = min(class_counts.values()) >= 2

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.3,
        random_state=42,
        stratify=y if use_stratify else None,
    )

    # Safety check after split
    if len(set(y_train)) < 2:
        message = (
            "Retraining skipped: training split has fewer than 2 classes. "
            f"Train classes: {sorted(set(y_train))}"
        )
        logger.warning(message)
        return {
            "status": "skipped",
            "reason": message,
            "class_counts": dict(class_counts),
            "train_rows": len(X_train),
            "test_rows": len(X_test),
        }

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
        "Retrained classifier | model=%s | accuracy=%.4f",
        model_path,
        accuracy,
    )

    return {
        "status": "trained",
        "model_path": str(model_path),
        "metrics_path": str(metrics_path),
        "accuracy": accuracy,
        "class_counts": dict(class_counts),
        "train_rows": len(X_train),
        "test_rows": len(X_test),
    }