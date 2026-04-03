from __future__ import annotations

from src.agents.retrieval_agent import RetrievalAgent
from src.core.state import create_case_state
from src.schemas.defect_case import DefectCase


def build_case_row() -> dict:
    return {
        "case_id": "DC-4001",
        "source": "customer_complaint",
        "product_id": "P-101",
        "sku": "SKU-EB-001",
        "product_name": "Wireless Earbuds",
        "supplier_id": "SUP-01",
        "supplier_name": "SoundTech Supplies",
        "location_id": "LOC-01",
        "location_type": "store",
        "region": "Florida",
        "batch_id": "B-5101",
        "order_id": "O-8101",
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


def test_retrieval_agent_requires_intake_first() -> None:
    state = create_case_state(build_case_row())
    agent = RetrievalAgent()

    result = agent.run(state)

    assert result.success is False
    assert "Run IntakeAgent first" in result.message


def test_retrieval_agent_returns_chunks_after_normalization() -> None:
    state = create_case_state(build_case_row())
    state.normalized_case = DefectCase(**state.raw_case)

    agent = RetrievalAgent()
    result = agent.run(state)

    assert result.success is True
    assert "retrieved_items" in result.payload
    assert isinstance(result.payload["retrieved_items"], list)