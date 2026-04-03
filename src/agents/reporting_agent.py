from __future__ import annotations

from src.agents.base_agent import BaseAgent
from src.schemas.agent_result import AgentResult
from src.schemas.case_state import CaseState


class ReportingAgent(BaseAgent):
    """
    Produces a final case summary using outputs from all prior agents.
    """

    def __init__(self) -> None:
        super().__init__(name="ReportingAgent")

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

        classification = (
            state.classification_result.payload.get("predicted_category")
            if state.classification_result
            else None
        )
        severity = (
            state.severity_result.payload.get("predicted_severity")
            if state.severity_result
            else None
        )
        severity_reasons = (
            state.severity_result.payload.get("reasons", [])
            if state.severity_result
            else []
        )
        root_cause = (
            state.root_cause_result.payload.get("predicted_root_cause")
            if state.root_cause_result
            else None
        )
        evidence_snippets = (
            state.root_cause_result.payload.get("evidence_snippets", [])
            if state.root_cause_result
            else []
        )
        recommended_action = (
            state.action_result.payload.get("recommended_action")
            if state.action_result
            else None
        )
        recommended_actions = (
            state.action_result.payload.get("recommended_actions", [])
            if state.action_result
            else []
        )
        assigned_team = (
            state.routing_result.payload.get("assigned_team")
            if state.routing_result
            else None
        )
        routing_basis = (
            state.routing_result.payload.get("routing_basis")
            if state.routing_result
            else None
        )

        summary = {
            "case_id": state.case_id,
            "product_name": case.product_name,
            "sku": case.sku,
            "source": case.source,
            "region": case.region,
            "defect_description": case.defect_description,
            "predicted_category": classification,
            "predicted_severity": severity,
            "severity_reasons": severity_reasons,
            "predicted_root_cause": root_cause,
            "evidence_snippets": evidence_snippets,
            "recommended_action": recommended_action,
            "recommended_actions": recommended_actions,
            "assigned_team": assigned_team,
            "routing_basis": routing_basis,
            "product_category": (
                state.product_context.product_category if state.product_context else None
            ),
            "supplier_name": (
                state.supplier_context.supplier_name if state.supplier_context else None
            ),
            "location_name": (
                state.location_context.location_name if state.location_context else None
            ),
        }

        state.add_audit_entry("ReportingAgent generated final case summary.")

        result = AgentResult(
            agent_name=self.name,
            success=True,
            message="Final reporting summary generated.",
            confidence=0.84,
            payload=summary,
        )

        state.reporting_result = result

        self.log_end(state.case_id, True)
        return result