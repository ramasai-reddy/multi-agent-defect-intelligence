from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.schemas.case_state import CaseState
from src.utils.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


def _ensure_report_dirs() -> tuple[Path, Path]:
    settings = get_settings()
    cases_dir = settings.reports_dir / "cases"
    batches_dir = settings.reports_dir / "batches"

    cases_dir.mkdir(parents=True, exist_ok=True)
    batches_dir.mkdir(parents=True, exist_ok=True)

    return cases_dir, batches_dir


def export_case_summary_json(state: CaseState, summary: dict[str, Any]) -> Path:
    """
    Save final case summary as JSON.
    """
    cases_dir, _ = _ensure_report_dirs()
    output_path = cases_dir / f"{state.case_id}_summary.json"

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    logger.info("Saved case JSON summary to %s", output_path)
    return output_path


def export_case_summary_markdown(state: CaseState, summary: dict[str, Any]) -> Path:
    """
    Save final case summary as Markdown.
    """
    cases_dir, _ = _ensure_report_dirs()
    output_path = cases_dir / f"{state.case_id}_summary.md"

    lines: list[str] = [
        f"# Case Summary - {state.case_id}",
        "",
    ]

    for key, value in summary.items():
        if isinstance(value, list):
            rendered = ", ".join(str(item) for item in value)
        else:
            rendered = str(value)
        lines.append(f"**{key}**: {rendered}")

    lines.append("")
    lines.append("## Audit Log")
    lines.append("")

    for entry in state.audit_log:
        lines.append(f"- {entry}")

    output_path.write_text("\n".join(lines), encoding="utf-8")

    logger.info("Saved case Markdown summary to %s", output_path)
    return output_path


def export_batch_summary_json(batch_name: str, payload: dict[str, Any]) -> Path:
    """
    Save batch summary as JSON.
    """
    _, batches_dir = _ensure_report_dirs()
    output_path = batches_dir / f"{batch_name}_batch_summary.json"

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    logger.info("Saved batch JSON summary to %s", output_path)
    return output_path


def export_batch_summary_markdown(batch_name: str, payload: dict[str, Any]) -> Path:
    """
    Save batch summary as Markdown.
    """
    _, batches_dir = _ensure_report_dirs()
    output_path = batches_dir / f"{batch_name}_batch_summary.md"

    lines: list[str] = [
        f"# Batch Summary - {batch_name}",
        "",
        f"**total_cases**: {payload.get('total_cases')}",
        "",
        "## Predicted Category Counts",
    ]

    for key, value in payload.get("predicted_category_counts", {}).items():
        lines.append(f"- {key}: {value}")

    lines.append("")
    lines.append("## Predicted Severity Counts")

    for key, value in payload.get("predicted_severity_counts", {}).items():
        lines.append(f"- {key}: {value}")

    lines.append("")
    lines.append("## Assigned Team Counts")

    for key, value in payload.get("assigned_team_counts", {}).items():
        lines.append(f"- {key}: {value}")

    output_path.write_text("\n".join(lines), encoding="utf-8")

    logger.info("Saved batch Markdown summary to %s", output_path)
    return output_path