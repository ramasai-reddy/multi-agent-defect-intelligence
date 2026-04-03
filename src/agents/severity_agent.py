from __future__ import annotations

from src.agents.base_agent import BaseAgent
from src.schemas.agent_result import AgentResult
from src.schemas.case_state import CaseState


class SeverityAgent(BaseAgent):
    """
    Predict severity using simple business rules.
    """

    def __init__(self) -> None:
        super().__init__(name="SeverityAgent")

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
        return_reason = case.return_reason.lower()
        complaint_text = case.complaint_text.lower()

        severity = "low"
        reasons: list[str] = []

        if state.product_context and state.product_context.risk_level == "high":
            severity = "medium"
            reasons.append("Product risk level is high.")

        if state.product_context and state.product_context.is_perishable:
            severity = "high"
            reasons.append("Product is perishable.")

        if "expired" in description or "expiry" in description or "expired" in return_reason:
            severity = "critical"
            reasons.append("Expiry-related issue detected.")

        if "missing" in description or "missing" in return_reason:
            if severity in {"low", "medium"}:
                severity = "medium"
            reasons.append("Missing component/accessory issue detected.")

        if "cracked" in description or "chipped" in description or "dented" in description:
            if severity == "low":
                severity = "medium"
            reasons.append("Physical damage detected.")

        if "battery" in description:
            severity = "high"
            reasons.append("Battery-related issue detected.")

        if case.quantity_affected >= 10:
            if severity == "low":
                severity = "medium"
            elif severity == "medium":
                severity = "high"
            reasons.append("Large affected quantity.")

        if case.unit_cost >= 30:
            if severity == "low":
                severity = "medium"
            reasons.append("Higher unit cost item.")

        if "customer reported" in complaint_text:
            reasons.append("Customer-facing issue reported.")

        state.add_audit_entry("SeverityAgent applied rule-based severity scoring.")

        result = AgentResult(
            agent_name=self.name,
            success=True,
            message="Severity scoring completed.",
            confidence=0.75,
            payload={
                "predicted_severity": severity,
                "reasons": reasons,
            },
        )

        state.severity_result = result

        self.log_end(state.case_id, True)
        return result