from __future__ import annotations

from src.agents.base_agent import BaseAgent
from src.ml.inference import predict_defect_category_from_case_row
from src.schemas.agent_result import AgentResult
from src.schemas.case_state import CaseState


class ClassificationAgent(BaseAgent):
    """
    Predict defect category using the trained baseline classifier.
    Falls back to 'unknown' if the model is not available yet.
    """

    def __init__(self) -> None:
        super().__init__(name="ClassificationAgent")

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

        warnings: list[str] = []
        predicted_category = "unknown"
        model_connected = False
        confidence = 0.45
        message = "Classification completed with fallback logic."

        try:
            predicted_category = predict_defect_category_from_case_row(
                state.normalized_case.model_dump()
            )
            model_connected = True
            confidence = 0.78
            message = "Classification completed using trained baseline model."
        except FileNotFoundError:
            warnings.append(
                "Trained model not found. Run 'python run.py train-baseline' first."
            )
        except Exception as exc:
            warnings.append(f"Classification fallback used due to error: {exc}")

        state.add_audit_entry(
            f"ClassificationAgent predicted category='{predicted_category}'."
        )

        result = AgentResult(
            agent_name=self.name,
            success=True,
            message=message,
            confidence=confidence,
            payload={
                "predicted_category": predicted_category,
                "model_connected": model_connected,
            },
            warnings=warnings,
        )

        state.classification_result = result

        self.log_end(state.case_id, True)
        return result