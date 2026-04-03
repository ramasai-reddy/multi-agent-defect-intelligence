from __future__ import annotations

from pathlib import Path

from src.agents import (
    ClassificationAgent,
    EnrichmentAgent,
    IntakeAgent,
    RetrievalAgent,
    SeverityAgent,
    SupervisorAgent,
)
from src.services.file_service import load_csv
from src.services.validation_service import validate_defect_case_dataframe
from src.utils.config import ensure_directories, get_settings


def test_settings_load() -> None:
    settings = get_settings()

    assert settings.app_env is not None
    assert settings.raw_data_dir is not None
    assert settings.default_timezone is not None


def test_directories_can_be_ensured() -> None:
    settings = get_settings()
    ensure_directories(settings)

    assert settings.data_dir.exists()
    assert settings.raw_data_dir.exists()
    assert settings.processed_data_dir.exists()


def test_sample_csv_exists_and_loads() -> None:
    settings = get_settings()
    file_path = settings.raw_data_dir / "defect_cases.csv"

    assert Path(file_path).exists()

    df = load_csv(file_path)
    assert not df.empty
    assert "case_id" in df.columns


def test_sample_csv_validates() -> None:
    settings = get_settings()
    file_path = settings.raw_data_dir / "defect_cases.csv"

    df = load_csv(file_path)
    validated_cases = validate_defect_case_dataframe(df)

    assert len(validated_cases) > 0
    assert validated_cases[0].case_id.startswith("DC-")


def test_agents_import_and_initialize() -> None:
    intake = IntakeAgent()
    enrichment = EnrichmentAgent()
    classification = ClassificationAgent()
    severity = SeverityAgent()
    retrieval = RetrievalAgent()
    supervisor = SupervisorAgent()

    assert intake.name == "IntakeAgent"
    assert enrichment.name == "EnrichmentAgent"
    assert classification.name == "ClassificationAgent"
    assert severity.name == "SeverityAgent"
    assert retrieval.name == "RetrievalAgent"
    assert supervisor.name == "SupervisorAgent"