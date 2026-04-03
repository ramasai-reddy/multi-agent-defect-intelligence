from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Product(BaseModel):
    """
    Master data schema for products.
    """

    model_config = ConfigDict(str_strip_whitespace=True)

    product_id: str = Field(..., min_length=1)
    sku: str = Field(..., min_length=1)
    product_name: str = Field(..., min_length=1)
    product_category: str = Field(..., min_length=1)
    brand: str = Field(..., min_length=1)

    unit_price: float = Field(..., ge=0)
    supplier_id: str = Field(..., min_length=1)

    is_fragile: bool = False
    is_perishable: bool = False
    risk_level: str = Field(default="medium", min_length=1)

    @field_validator(
        "product_id",
        "sku",
        "product_name",
        "product_category",
        "brand",
        "supplier_id",
        "risk_level",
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