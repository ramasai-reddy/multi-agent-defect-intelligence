from __future__ import annotations

from src.agents.base_agent import BaseAgent
from src.schemas.agent_result import AgentResult
from src.schemas.case_state import CaseState


class RootCauseAgent(BaseAgent):
    """
    Infer likely root cause using current case details and retrieved evidence.
    """

    def __init__(self) -> None:
        super().__init__(name="RootCauseAgent")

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

        predicted_root_cause = "unclear"
        evidence_snippets: list[str] = []
        confidence = 0.68

        retrieval_mode = None
        if state.retrieval_result:
            retrieval_mode = state.retrieval_result.payload.get("retrieval_mode")
            retrieved_items = state.retrieval_result.payload.get("retrieved_items", [])
            evidence_snippets = [item["text"][:120] for item in retrieved_items[:2]]

        if "expired" in description or "expiry" in description:
            predicted_root_cause = "store_operations"
        elif "label" in description or "barcode" in description:
            predicted_root_cause = "labeling_system_issue"
        elif "torn" in description or "packaging" in description:
            predicted_root_cause = "packaging_design_issue"
        elif "cracked" in description or "dented" in description or "shipment" in description:
            predicted_root_cause = "transit_damage"
        elif state.supplier_context and state.supplier_context.historical_defect_rate >= 3.0:
            predicted_root_cause = "supplier_manufacturing"

        if retrieval_mode == "tfidf_index" and evidence_snippets:
            confidence = 0.75

        state.add_audit_entry(
            f"RootCauseAgent inferred root cause='{predicted_root_cause}'."
        )

        result = AgentResult(
            agent_name=self.name,
            success=True,
            message="Root cause inference completed.",
            confidence=confidence,
            payload={
                "predicted_root_cause": predicted_root_cause,
                "evidence_snippets": evidence_snippets,
            },
        )

        state.root_cause_result = result

        self.log_end(state.case_id, True)
        return result