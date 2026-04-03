from __future__ import annotations

import pandas as pd

from src.services.preprocessing_service import preprocess_defect_cases
from src.utils.text_cleaning import clean_defect_text, derive_defect_text


def test_clean_defect_text() -> None:
    text = "  Packaging Torn!!! Missing Earbud.  "
    cleaned = clean_defect_text(text)

    assert cleaned == "packaging torn missing earbud"


def test_derive_defect_text() -> None:
    row = pd.Series(
        {
            "defect_description": "Packaging torn",
            "complaint_text": "Customer reported missing earbud",
            "return_reason": "missing accessory",
            "inspection_notes": "Seal weak",
        }
    )

    combined = derive_defect_text(row)

    assert "Packaging torn" in combined
    assert "Seal weak" in combined


def test_preprocess_defect_cases_adds_expected_columns() -> None:
    df = pd.DataFrame(
        [
            {
                "case_id": "DC-1",
                "source": "customer_complaint",
                "product_id": "P-101",
                "sku": "SKU-1",
                "product_name": "Wireless Earbuds",
                "supplier_id": "SUP-1",
                "supplier_name": "ABC Supplier",
                "location_id": "LOC-1",
                "location_type": "store",
                "region": "Florida",
                "batch_id": "B-1",
                "order_id": "O-1",
                "defect_description": "Packaging torn!!!",
                "complaint_text": "Customer reported missing item",
                "return_reason": "missing accessory",
                "inspection_notes": "Seal weak",
                "defect_date": "2026-03-28",
                "quantity_affected": 2,
                "unit_cost": 24.99,
                "currency": "USD",
                "reported_by": "store_manager",
                "status": "new",
            }
        ]
    )

    processed_df = preprocess_defect_cases(df)

    expected_columns = {
        "combined_text",
        "combined_text_clean",
        "defect_description_clean",
        "complaint_text_clean",
        "return_reason_clean",
        "inspection_notes_clean",
        "defect_year",
        "defect_month",
        "defect_day",
        "is_high_quantity",
        "is_high_unit_cost",
        "text_length",
        "word_count",
    }

    assert expected_columns.issubset(set(processed_df.columns))
    assert processed_df.loc[0, "combined_text_clean"] != ""
    assert processed_df.loc[0, "word_count"] > 0