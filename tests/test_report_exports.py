from __future__ import annotations

from pathlib import Path

from src.pipelines.batch_case_pipeline import run_batch_case_pipeline
from src.pipelines.case_pipeline import run_case_pipeline_and_export


def build_case_row() -> dict:
    return {
        "case_id": "DC-5001",
        "source": "customer_complaint",
        "product_id": "P-101",
        "sku": "SKU-EB-001",
        "product_name": "Wireless Earbuds",
        "supplier_id": "SUP-01",
        "supplier_name": "SoundTech Supplies",
        "location_id": "LOC-01",
        "location_type": "store",
        "region": "Florida",
        "batch_id": "B-6001",
        "order_id": "O-9001",
        "defect_description": "Packaging torn and missing accessory.",
        "complaint_text": "Customer reported missing earbud.",
        "return_reason": "missing accessory",
        "inspection_notes": "Seal weak during inspection.",
        "defect_date": "2026-03-28",
        "quantity_affected": 2,
        "unit_cost": 24.99,
        "currency": "USD",
        "reported_by": "store_manager",
        "status": "new",
    }


def test_run_case_pipeline_and_export() -> None:
    result = run_case_pipeline_and_export(build_case_row())

    assert result["case_id"] == "DC-5001"
    assert Path(result["json_path"]).exists()
    assert Path(result["markdown_path"]).exists()
    assert "final_summary" in result


def test_run_batch_case_pipeline() -> None:
    result = run_batch_case_pipeline(limit=2, batch_name="pytest_batch")

    assert result["total_cases"] == 2
    assert Path(result["json_path"]).exists()
    assert Path(result["markdown_path"]).exists()
    assert isinstance(result["predicted_category_counts"], dict)