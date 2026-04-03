from __future__ import annotations

from typing import Any

from src.schemas.case_state import CaseState


def create_case_state(raw_case: dict[str, Any]) -> CaseState:
    """
    Build a CaseState object from raw input data.
    """
    case_id = str(raw_case.get("case_id", "")).strip()
    if not case_id:
        raise ValueError("raw_case must include a non-empty case_id")

    return CaseState(
        case_id=case_id,
        raw_case=raw_case,
    )


def append_audit(state: CaseState, message: str) -> None:
    """
    Append a message to the case audit log.
    """
    state.add_audit_entry(message)