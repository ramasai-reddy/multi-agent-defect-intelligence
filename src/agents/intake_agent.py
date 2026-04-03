from __future__ import annotations

from src.agents.base_agent import BaseAgent
from src.core.exceptions import SchemaValidationError
from src.schemas.agent_result import AgentResult
from src.schemas.case_state import CaseState
from src.schemas.defect_case import DefectCase


class IntakeAgent(BaseAgent):
    """
    Validates and normalizes incoming raw defect case data.
    """

    def __init__(self) -> None:
        super().__init__(name="IntakeAgent")

    def run(self, state: CaseState) -> AgentResult:
        timer=self.log_start(state.case_id)

        try:
            normalized_case = DefectCase(**state.raw_case)
            state.normalized_case = normalized_case
            state.add_audit_entry("IntakeAgent validated and normalized raw case data.")

            result = AgentResult(
                agent_name=self.name,
                success=True,
                message="Raw case validated successfully.",
                confidence=1.0,
                payload={"case_id": normalized_case.case_id},
            )

            self.log_end(state.case_id, True, timer)
            return result

        except Exception as exc:
            self.log_end(state.case_id, False)
            raise SchemaValidationError(
                f"IntakeAgent failed for case_id={state.case_id}: {exc}"
            ) from exc