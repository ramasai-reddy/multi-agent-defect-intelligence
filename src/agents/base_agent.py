from __future__ import annotations

from abc import ABC, abstractmethod

from src.schemas.agent_result import AgentResult
from src.schemas.case_state import CaseState
from src.utils.logger import get_logger
from src.utils.timing import Timer


class BaseAgent(ABC):
    """
    Base class for all agents in the system.
    """

    def __init__(self, name: str) -> None:
        self.name = name
        self.logger = get_logger(self.__class__.__name__)

    @abstractmethod
    def run(self, state: CaseState) -> AgentResult:
        raise NotImplementedError

    def log_start(self, case_id: str) -> Timer:
        timer = Timer()
        timer.start()
        self.logger.info("Starting %s for case_id=%s", self.name, case_id)
        return timer

    def log_end(self, case_id: str, success: bool, timer: Timer | None = None) -> None:
        elapsed = None
        if timer is not None:
            result = timer.stop()
            elapsed = round(result.elapsed_seconds, 4)

        self.logger.info(
            "Finished %s for case_id=%s | success=%s | elapsed_seconds=%s",
            self.name,
            case_id,
            success,
            elapsed,
        )