from __future__ import annotations

from src.agents.base_agent import BaseAgent
from src.schemas.agent_result import AgentResult
from src.schemas.case_state import CaseState


class RoutingAgent(BaseAgent):
    """
    Route cases to the appropriate business team using basic rules.
    """

    def __init__(self) -> None:
        super().__init__(name="RoutingAgent")

    def run(self, state: CaseState) -> AgentResult:
        timer=self.log_start(state.case_id)

        if state.normalized_case is None:
            result = AgentResult(
                agent_name=self.name,
                success=False,
                message="Normalized case is missing. Run IntakeAgent first.",
                confidence=0.0,
            )
            self.log_end(state.case_id, False, timer)
            return result

        case = state.normalized_case
        description = case.defect_description.lower()
        severity = (
            state.severity_result.payload.get("predicted_severity")
            if state.severity_result
            else "medium"
        )

        assigned_team = "quality_ops"
        routing_reason = "Default routing."

        if "label" in description:
            assigned_team = "label_compliance_team"
            routing_reason = "Labeling issue detected."
        elif "expired" in description or "expiry" in description:
            assigned_team = "store_compliance_team"
            routing_reason = "Expiry-related issue detected."
        elif "cracked" in description or "dented" in description or "shipment" in description:
            assigned_team = "logistics_quality_team"
            routing_reason = "Transit/handling damage suspected."
        elif state.supplier_context and state.supplier_context.historical_defect_rate >= 3.0:
            assigned_team = "supplier_quality_team"
            routing_reason = "Supplier defect rate is elevated."
        elif severity in {"high", "critical"}:
            assigned_team = "central_quality_escalations"
            routing_reason = "High-severity case."

        state.add_audit_entry("RoutingAgent applied rule-based team assignment.")

        result = AgentResult(
            agent_name=self.name,
            success=True,
            message="Routing completed.",
            confidence=0.74,
            payload={
                "assigned_team": assigned_team,
                "routing_basis": routing_reason,
            },
        )

        state.routing_result = result

        self.log_end(state.case_id, True)
        return result