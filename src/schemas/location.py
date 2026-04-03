from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.core.enums import LocationType


class Location(BaseModel):
    """
    Master data schema for locations such as stores and warehouses.
    """

    model_config = ConfigDict(use_enum_values=True, str_strip_whitespace=True)

    location_id: str = Field(..., min_length=1)
    location_name: str = Field(..., min_length=1)
    location_type: LocationType
    region: str = Field(..., min_length=1)
    country: str = Field(..., min_length=1)
    active_flag: bool = True

    @field_validator(
        "location_id",
        "location_name",
        "region",
        "country",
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