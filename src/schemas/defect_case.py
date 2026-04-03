from __future__ import annotations

from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.core.enums import CaseStatus, LocationType, SourceType


class DefectCase(BaseModel):
    """
    Main schema representing a single retail defect case.
    """

    model_config = ConfigDict(use_enum_values=True, str_strip_whitespace=True)

    case_id: str = Field(..., min_length=1)
    source: SourceType
    product_id: str = Field(..., min_length=1)
    sku: str = Field(..., min_length=1)
    product_name: str = Field(..., min_length=1)

    supplier_id: str = Field(..., min_length=1)
    supplier_name: Optional[str] = ""

    location_id: str = Field(..., min_length=1)
    location_type: LocationType
    region: str = Field(..., min_length=1)

    batch_id: Optional[str] = ""
    order_id: Optional[str] = ""

    defect_description: str = Field(..., min_length=1)
    complaint_text: Optional[str] = ""
    return_reason: Optional[str] = ""
    inspection_notes: Optional[str] = ""

    defect_date: date

    quantity_affected: int = Field(..., ge=0)
    unit_cost: float = Field(..., ge=0)
    currency: str = Field(default="USD", min_length=3, max_length=3)

    reported_by: str = Field(..., min_length=1)
    status: CaseStatus = CaseStatus.NEW

    @field_validator(
        "case_id",
        "product_id",
        "sku",
        "product_name",
        "supplier_id",
        "location_id",
        "region",
        "defect_description",
        "reported_by",
        mode="before",
    )
    @classmethod
    def validate_required_text(cls, value: object) -> str:
        if value is None:
            raise ValueError("Field cannot be null.")
        value = str(value).strip()
        if not value:
            raise ValueError("Field cannot be blank.")
        return value

    @field_validator(
        "supplier_name",
        "batch_id",
        "order_id",
        "complaint_text",
        "return_reason",
        "inspection_notes",
        mode="before",
    )
    @classmethod
    def normalize_optional_text(cls, value: object) -> str:
        if value is None:
            return ""
        return str(value).strip()

    @field_validator("currency", mode="before")
    @classmethod
    def normalize_currency(cls, value: object) -> str:
        if value is None:
            return "USD"
        value = str(value).strip().upper()
        return value if value else "USD"