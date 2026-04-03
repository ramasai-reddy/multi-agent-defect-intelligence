from __future__ import annotations

from pydantic import ValidationError

from src.schemas.agent_result import AgentResult
from src.schemas.case_state import CaseState
from src.schemas.defect_case import DefectCase
from src.schemas.location import Location
from src.schemas.product import Product
from src.schemas.supplier import Supplier


def build_valid_defect_case() -> dict:
    return {
        "case_id": "DC-2001",
        "source": "customer_complaint",
        "product_id": "P-101",
        "sku": "SKU-EB-001",
        "product_name": "Wireless Earbuds",
        "supplier_id": "SUP-01",
        "supplier_name": "SoundTech Supplies",
        "location_id": "LOC-01",
        "location_type": "store",
        "region": "Florida",
        "batch_id": "B-3001",
        "order_id": "O-7001",
        "defect_description": "Packaging torn and missing accessory.",
        "complaint_text": "Customer reported a missing earbud.",
        "return_reason": "missing accessory",
        "inspection_notes": "Seal looked weak.",
        "defect_date": "2026-03-28",
        "quantity_affected": 2,
        "unit_cost": 24.99,
        "currency": "usd",
        "reported_by": "store_manager",
        "status": "new",
    }


def test_defect_case_valid_creation() -> None:
    case = DefectCase(**build_valid_defect_case())

    assert case.case_id == "DC-2001"
    assert case.source == "customer_complaint"
    assert case.location_type == "store"
    assert case.currency == "USD"
    assert case.quantity_affected == 2


def test_defect_case_invalid_negative_quantity() -> None:
    payload = build_valid_defect_case()
    payload["quantity_affected"] = -1

    try:
        DefectCase(**payload)
        assert False, "ValidationError expected for negative quantity_affected"
    except ValidationError:
        assert True


def test_product_schema_valid_creation() -> None:
    product = Product(
        product_id="P-101",
        sku="SKU-EB-001",
        product_name="Wireless Earbuds",
        product_category="Electronics",
        brand="SoundMax",
        unit_price=24.99,
        supplier_id="SUP-01",
        is_fragile=True,
        is_perishable=False,
        risk_level="high",
    )

    assert product.product_id == "P-101"
    assert product.is_fragile is True


def test_supplier_schema_valid_creation() -> None:
    supplier = Supplier(
        supplier_id="SUP-01",
        supplier_name="SoundTech Supplies",
        country="USA",
        supplier_tier="tier_1",
        historical_defect_rate=1.8,
        active_flag=True,
    )

    assert supplier.supplier_name == "SoundTech Supplies"
    assert supplier.active_flag is True


def test_location_schema_valid_creation() -> None:
    location = Location(
        location_id="LOC-01",
        location_name="Tampa Store 101",
        location_type="store",
        region="Florida",
        country="USA",
        active_flag=True,
    )

    assert location.location_type == "store"
    assert location.country == "USA"


def test_agent_result_and_case_state_creation() -> None:
    result = AgentResult(
        agent_name="ClassificationAgent",
        success=True,
        message="Placeholder result",
        confidence=0.42,
        payload={"predicted_category": "unknown"},
    )

    state = CaseState(
        case_id="DC-2001",
        raw_case=build_valid_defect_case(),
    )
    state.classification_result = result
    state.add_audit_entry("Test audit entry")

    assert state.case_id == "DC-2001"
    assert state.classification_result is not None
    assert len(state.audit_log) == 1