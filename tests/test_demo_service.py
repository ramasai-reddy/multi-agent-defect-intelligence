from __future__ import annotations

from pathlib import Path

from src.services.demo_service import (
    get_demo_case_ids,
    get_demo_case_row,
    write_demo_summary_file,
)


def test_get_demo_case_row() -> None:
    row = get_demo_case_row(0)

    assert isinstance(row, dict)
    assert "case_id" in row
    assert row["case_id"].startswith("DC-")


def test_get_demo_case_ids() -> None:
    case_ids = get_demo_case_ids(limit=3)

    assert len(case_ids) == 3
    assert all(case_id.startswith("DC-") for case_id in case_ids)


def test_write_demo_summary_file() -> None:
    output_path = write_demo_summary_file(limit=3)

    assert Path(output_path).exists()
    content = Path(output_path).read_text(encoding="utf-8")
    assert "DC-" in content