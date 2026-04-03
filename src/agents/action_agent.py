from __future__ import annotations

from src.agents.base_agent import BaseAgent
from src.schemas.agent_result import AgentResult
from src.schemas.case_state import CaseState


class ActionAgent(BaseAgent):
    """
    Recommend next actions using simple business rules.
    """

    def __init__(self) -> None:
        super().__init__(name="ActionAgent")

    def run(self, state: CaseState) -> AgentResult:
        #self.log_start(state.case_id)
        timer = self.log_start(state.case_id)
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

        actions: list[str] = []

        if severity == "critical":
            actions.extend(["quarantine_inventory", "recall_review", "qa_review"])
        elif severity == "high":
            actions.extend(["quarantine_inventory", "qa_review"])
        elif severity == "medium":
            actions.extend(["qa_review", "manual_review"])
        else:
            actions.append("manual_review")

        if "label" in description:
            actions.append("relabel_batch")

        if "transit" in description or "cracked" in description or "dented" in description:
            actions.append("logistics_investigation")

        if state.supplier_context and state.supplier_context.historical_defect_rate >= 3.0:
            actions.append("supplier_escalation")

        # remove duplicates while preserving order
        deduped_actions = list(dict.fromkeys(actions))
        primary_action = deduped_actions[0] if deduped_actions else "manual_review"

        state.add_audit_entry("ActionAgent applied rule-based action recommendations.")

        result = AgentResult(
            agent_name=self.name,
            success=True,
            message="Action recommendation completed.",
            confidence=0.72,
            payload={
                "recommended_action": primary_action,
                "recommended_actions": deduped_actions,
            },
        )

        state.action_result = result

        self.log_end(state.case_id, True)
        return result