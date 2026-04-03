from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Supplier(BaseModel):
    """
    Master data schema for suppliers.
    """

    model_config = ConfigDict(str_strip_whitespace=True)

    supplier_id: str = Field(..., min_length=1)
    supplier_name: str = Field(..., min_length=1)
    country: str = Field(..., min_length=1)
    supplier_tier: str = Field(..., min_length=1)

    historical_defect_rate: float = Field(default=0.0, ge=0)
    active_flag: bool = True

    @field_validator(
        "supplier_id",
        "supplier_name",
        "country",
        "supplier_tier",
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