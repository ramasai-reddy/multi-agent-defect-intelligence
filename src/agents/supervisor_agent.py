from __future__ import annotations

from src.agents.action_agent import ActionAgent
from src.agents.base_agent import BaseAgent
from src.agents.classification_agent import ClassificationAgent
from src.agents.enrichment_agent import EnrichmentAgent
from src.agents.intake_agent import IntakeAgent
from src.agents.reporting_agent import ReportingAgent
from src.agents.retrieval_agent import RetrievalAgent
from src.agents.root_cause_agent import RootCauseAgent
from src.agents.routing_agent import RoutingAgent
from src.agents.severity_agent import SeverityAgent
from src.schemas.agent_result import AgentResult
from src.schemas.case_state import CaseState


class SupervisorAgent(BaseAgent):
    """
    Orchestrates the end-to-end case workflow.
    """

    def __init__(self) -> None:
        super().__init__(name="SupervisorAgent")
        self.intake_agent = IntakeAgent()
        self.enrichment_agent = EnrichmentAgent()
        self.classification_agent = ClassificationAgent()
        self.severity_agent = SeverityAgent()
        self.retrieval_agent = RetrievalAgent()
        self.root_cause_agent = RootCauseAgent()
        self.action_agent = ActionAgent()
        self.routing_agent = RoutingAgent()
        self.reporting_agent = ReportingAgent()

    def run(self, state: CaseState) -> AgentResult:
        timer=self.log_start(state.case_id)

        ordered_results: list[AgentResult] = []

        for agent in [
            self.intake_agent,
            self.enrichment_agent,
            self.classification_agent,
            self.severity_agent,
            self.retrieval_agent,
            self.root_cause_agent,
            self.action_agent,
            self.routing_agent,
            self.reporting_agent,
        ]:
            result = agent.run(state)
            ordered_results.append(result)

        state.add_audit_entry("SupervisorAgent completed the end-to-end workflow.")

        final_summary = (
            state.reporting_result.payload if state.reporting_result else {}
        )

        result = AgentResult(
            agent_name=self.name,
            success=True,
            message="Supervisor workflow completed.",
            confidence=1.0,
            payload={
                "case_id": state.case_id,
                "steps_completed": len(ordered_results),
                "agent_results": [item.model_dump() for item in ordered_results],
                "final_summary": final_summary,
            },
        )

        self.log_end(state.case_id, True, timer)
        return result