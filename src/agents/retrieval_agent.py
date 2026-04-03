from __future__ import annotations

from src.agents.base_agent import BaseAgent
from src.rag.retrieval import retrieve_relevant_chunks
from src.schemas.agent_result import AgentResult
from src.schemas.case_state import CaseState


class RetrievalAgent(BaseAgent):
    """
    Retrieves similar knowledge chunks using the local RAG foundation.
    """

    def __init__(self) -> None:
        super().__init__(name="RetrievalAgent")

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
        query = " ".join(
            [
                case.defect_description,
                case.complaint_text,
                case.return_reason,
                case.inspection_notes,
            ]
        ).strip()

        retrieved_items = retrieve_relevant_chunks(query=query, top_k=3)

        state.add_audit_entry(
            f"RetrievalAgent retrieved {len(retrieved_items)} relevant knowledge chunks."
        )

        result = AgentResult(
            agent_name=self.name,
            success=True,
            message="Retrieval completed using local chunk search.",
            confidence=0.65 if retrieved_items else 0.2,
            payload={
                "query": query,
                "retrieved_items": retrieved_items,
                "vector_store_connected": False,
            },
        )

        state.retrieval_result = result

        self.log_end(state.case_id, True)
        return result