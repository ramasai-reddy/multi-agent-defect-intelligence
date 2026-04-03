from __future__ import annotations

from pathlib import Path

from src.pipelines.retraining_pipeline import run_retraining_pipeline
from src.services.feedback_service import record_feedback


def test_record_feedback_creates_file() -> None:
    path = record_feedback(
        case_id="DC-TEST-1",
        corrected_category="packaging_defect",
        notes="Test feedback entry",
    )

    assert Path(path).exists()


def test_retraining_pipeline_runs() -> None:
    result = run_retraining_pipeline()

    assert "status" in result
    assert result["status"] in {"trained", "skipped"}

    if result["status"] == "trained":
        assert "model_path" in result
        assert "accuracy" in result
        assert result["train_rows"] > 0
    else:
        assert "reason" in result