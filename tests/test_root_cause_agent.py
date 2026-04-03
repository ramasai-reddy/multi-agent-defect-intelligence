from __future__ import annotations

from src.agents.retrieval_agent import RetrievalAgent
from src.agents.root_cause_agent import RootCauseAgent
from src.core.state import create_case_state
from src.schemas.defect_case import DefectCase


def build_case_row() -> dict:
    return {
        "case_id": "DC-4002",
        "source": "store_audit",
        "product_id": "P-105",
        "sku": "SKU-SN-005",
        "product_name": "Protein Snack Bar",
        "supplier_id": "SUP-05",
        "supplier_name": "NutriPack Foods",
        "location_id": "LOC-05",
        "location_type": "store",
        "region": "New York",
        "batch_id": "B-5201",
        "order_id": "O-8201",
        "defect_description": "Expired product found on shelf.",
        "complaint_text": "Store audit found expired bars.",
        "return_reason": "expiry issue",
        "inspection_notes": "Best before date already passed.",
        "defect_date": "2026-03-25",
        "quantity_affected": 12,
        "unit_cost": 2.99,
        "currency": "USD",
        "reported_by": "store_auditor",
        "status": "new",
    }


def test_root_cause_agent_requires_intake_first() -> None:
    state = create_case_state(build_case_row())
    agent = RootCauseAgent()

    result = agent.run(state)

    assert result.success is False
    assert "Run IntakeAgent first" in result.message


def test_root_cause_agent_produces_prediction() -> None:
    state = create_case_state(build_case_row())
    state.normalized_case = DefectCase(**state.raw_case)

    retrieval = RetrievalAgent()
    retrieval.run(state)

    agent = RootCauseAgent()
    result = agent.run(state)

    assert result.success is True
    assert result.payload["predicted_root_cause"] is not None
    assert "evidence_snippets" in result.payload