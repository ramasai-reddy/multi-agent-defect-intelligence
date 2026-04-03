from __future__ import annotations

from src.services.training_data_service import (
    build_training_dataframe,
    get_training_features_and_target,
    infer_defect_category,
)


def test_infer_defect_category_expiry() -> None:
    text = "expired product found on shelf best before date passed"
    category = infer_defect_category(text)
    assert category == "expiry_issue"


def test_infer_defect_category_labeling() -> None:
    text = "incorrect size label barcode mismatch on package"
    category = infer_defect_category(text)
    assert category == "labeling_error"


def test_build_training_dataframe_has_target() -> None:
    df = build_training_dataframe()

    assert "target_defect_category" in df.columns
    assert len(df) > 0


def test_get_training_features_and_target() -> None:
    df = build_training_dataframe()
    X, y = get_training_features_and_target(df)

    assert len(X) == len(y)
    assert X.iloc[0] is not None
    assert y.iloc[0] is not None