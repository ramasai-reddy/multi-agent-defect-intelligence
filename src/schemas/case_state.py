from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from src.schemas.agent_result import AgentResult
from src.schemas.defect_case import DefectCase
from src.schemas.location import Location
from src.schemas.product import Product
from src.schemas.supplier import Supplier


class CaseState(BaseModel):
    """
    Shared state object passed between agents.
    """

    model_config = ConfigDict(arbitrary_types_allowed=True)

    case_id: str = Field(..., min_length=1)

    raw_case: dict[str, Any] = Field(default_factory=dict)
    normalized_case: DefectCase | None = None

    product_context: Product | None = None
    supplier_context: Supplier | None = None
    location_context: Location | None = None

    classification_result: AgentResult | None = None
    severity_result: AgentResult | None = None
    retrieval_result: AgentResult | None = None
    root_cause_result: AgentResult | None = None
    action_result: AgentResult | None = None
    routing_result: AgentResult | None = None
    reporting_result: AgentResult | None = None

    audit_log: list[str] = Field(default_factory=list)

    def add_audit_entry(self, message: str) -> None:
        self.audit_log.append(message)