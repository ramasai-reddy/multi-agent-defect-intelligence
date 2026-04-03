from __future__ import annotations

from typing import Any

import pandas as pd
from pydantic import ValidationError as PydanticValidationError

from src.core.exceptions import SchemaValidationError
from src.schemas.defect_case import DefectCase
from src.utils.logger import get_logger

logger = get_logger(__name__)


REQUIRED_DEFECT_CASE_COLUMNS = [
    "case_id",
    "source",
    "product_id",
    "sku",
    "product_name",
    "supplier_id",
    "supplier_name",
    "location_id",
    "location_type",
    "region",
    "batch_id",
    "order_id",
    "defect_description",
    "complaint_text",
    "return_reason",
    "inspection_notes",
    "defect_date",
    "quantity_affected",
    "unit_cost",
    "currency",
    "reported_by",
    "status",
]


def validate_required_columns(df: pd.DataFrame, required_columns: list[str]) -> None:
    """
    Ensure a DataFrame contains all required columns.
    """
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        raise SchemaValidationError(
            f"Missing required columns: {', '.join(missing_columns)}"
        )


def validate_defect_case_row(row: dict[str, Any]) -> DefectCase:
    """
    Validate and parse a single row into a DefectCase schema.
    """
    try:
        return DefectCase(**row)
    except PydanticValidationError as exc:
        raise SchemaValidationError(str(exc)) from exc


def validate_defect_case_dataframe(df: pd.DataFrame) -> list[DefectCase]:
    """
    Validate all rows in a defect case DataFrame.
    Returns a list of validated DefectCase objects.
    """
    validate_required_columns(df, REQUIRED_DEFECT_CASE_COLUMNS)

    validated_cases: list[DefectCase] = []
    errors: list[str] = []

    for index, row in df.iterrows():
        row_dict = row.to_dict()
        try:
            validated_case = validate_defect_case_row(row_dict)
            validated_cases.append(validated_case)
        except SchemaValidationError as exc:
            errors.append(f"Row {index}: {exc}")

    if errors:
        error_message = "\n".join(errors[:10])
        raise SchemaValidationError(
            f"Validation failed for {len(errors)} row(s).\n{error_message}"
        )

    logger.info("Validated %s defect case row(s) successfully.", len(validated_cases))
    return validated_cases