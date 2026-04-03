from __future__ import annotations

from collections import Counter
from typing import Any

from src.pipelines.case_pipeline import run_case_pipeline
from src.services.file_service import load_csv
from src.services.report_service import (
    export_batch_summary_json,
    export_batch_summary_markdown,
)
from src.utils.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


def run_batch_case_pipeline(
    file_name: str = "defect_cases.csv",
    limit: int | None = None,
    batch_name: str = "sample",
) -> dict[str, Any]:
    """
    Run the full workflow for multiple cases and export aggregate summaries.
    """
    settings = get_settings()
    file_path = settings.raw_data_dir / file_name
    df = load_csv(file_path)

    if limit is not None and limit > 0:
        df = df.head(limit)

    case_summaries: list[dict[str, Any]] = []

    category_counter: Counter = Counter()
    severity_counter: Counter = Counter()
    team_counter: Counter = Counter()

    for _, row in df.iterrows():
        row_dict = row.to_dict()
        _, final_summary = run_case_pipeline(row_dict)
        case_summaries.append(final_summary)

        category_counter.update([final_summary.get("predicted_category", "unknown")])
        severity_counter.update([final_summary.get("predicted_severity", "unknown")])
        team_counter.update([final_summary.get("assigned_team", "unknown")])

    batch_payload = {
        "batch_name": batch_name,
        "total_cases": len(case_summaries),
        "predicted_category_counts": dict(category_counter),
        "predicted_severity_counts": dict(severity_counter),
        "assigned_team_counts": dict(team_counter),
        "cases": case_summaries,
    }

    json_path = export_batch_summary_json(batch_name, batch_payload)
    markdown_path = export_batch_summary_markdown(batch_name, batch_payload)

    logger.info(
        "Completed batch case pipeline | batch=%s total_cases=%s",
        batch_name,
        len(case_summaries),
    )

    return {
        "batch_name": batch_name,
        "total_cases": len(case_summaries),
        "json_path": str(json_path),
        "markdown_path": str(markdown_path),
        "predicted_category_counts": dict(category_counter),
        "predicted_severity_counts": dict(severity_counter),
        "assigned_team_counts": dict(team_counter),
    }