from __future__ import annotations

from typing import Any

from src.agents.supervisor_agent import SupervisorAgent
from src.core.state import create_case_state
from src.schemas.case_state import CaseState
from src.services.report_service import (
    export_case_summary_json,
    export_case_summary_markdown,
)
from src.utils.logger import get_logger
from src.utils.timing import Timer

logger = get_logger(__name__)


def run_case_pipeline(row_dict: dict[str, Any]) -> tuple[CaseState, dict[str, Any]]:
    """
    Run the full supervisor workflow for a single case row.
    """
    timer = Timer()
    timer.start()

    state = create_case_state(row_dict)
    supervisor = SupervisorAgent()
    result = supervisor.run(state)

    final_summary = result.payload.get("final_summary", {})

    timing_result = timer.stop()
    final_summary["pipeline_elapsed_seconds"] = round(
        timing_result.elapsed_seconds, 4
    )

    logger.info(
        "Completed case pipeline for case_id=%s | elapsed_seconds=%.4f",
        state.case_id,
        timing_result.elapsed_seconds,
    )
    return state, final_summary


def run_case_pipeline_and_export(row_dict: dict[str, Any]) -> dict[str, Any]:
    """
    Run a single case and export JSON + Markdown summaries.
    """
    state, final_summary = run_case_pipeline(row_dict)

    json_path = export_case_summary_json(state, final_summary)
    md_path = export_case_summary_markdown(state, final_summary)

    return {
        "case_id": state.case_id,
        "json_path": str(json_path),
        "markdown_path": str(md_path),
        "final_summary": final_summary,
    }