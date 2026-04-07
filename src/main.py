from __future__ import annotations

import typer
from rich.console import Console
from rich.table import Table

from src.agents.classification_agent import ClassificationAgent
from src.agents.enrichment_agent import EnrichmentAgent
from src.agents.intake_agent import IntakeAgent
from src.agents.retrieval_agent import RetrievalAgent
from src.agents.root_cause_agent import RootCauseAgent
from src.agents.severity_agent import SeverityAgent
from src.agents.supervisor_agent import SupervisorAgent
from src.core.constants import APP_NAME, APP_VERSION, PLANNED_AGENTS
from src.core.exceptions import DataLoadError, SchemaValidationError
from src.core.state import create_case_state
from src.ml.inference import (
    predict_defect_category_from_case_row,
    predict_defect_category_from_text,
)
from src.ml.train_classifier import load_metrics, train_baseline_classifier
from src.pipelines.batch_case_pipeline import run_batch_case_pipeline
from src.pipelines.batch_pipeline import run_batch_preprocessing
from src.pipelines.case_pipeline import run_case_pipeline_and_export
from src.pipelines.retraining_pipeline import run_retraining_pipeline
from src.rag.debug_store import save_chunk_store_debug
from src.rag.indexing import build_tfidf_index
from src.services.feedback_service import record_feedback
from src.services.file_service import load_csv
from src.services.preprocessing_service import preprocess_defect_cases
from src.services.validation_service import validate_defect_case_dataframe
from src.utils.config import ensure_directories, get_settings
from src.utils.logger import setup_logger

app = typer.Typer(help="CLI for the Multi-Agent Defect Intelligence System")
console = Console()


@app.callback()
def main() -> None:
    settings = get_settings()
    setup_logger(settings.log_level)


@app.command()
def healthcheck() -> None:
    settings = get_settings()
    ensure_directories(settings)
    console.print(f"[bold green]{APP_NAME}[/bold green]")
    console.print(f"Version: [cyan]{APP_VERSION}[/cyan]")
    console.print("Status: [bold green]OK[/bold green]")


@app.command()
def show_config() -> None:
    settings = get_settings()
    ensure_directories(settings)
    table = Table(title="Application Configuration")
    table.add_column("Setting", style="bold cyan")
    table.add_column("Value", style="white")
    for key, value in settings.as_dict().items():
        table.add_row(key, str(value))
    console.print(table)


@app.command()
def list_agents() -> None:
    table = Table(title="Planned Agents")
    table.add_column("Order", style="bold cyan")
    table.add_column("Agent Name", style="white")
    for index, agent_name in enumerate(PLANNED_AGENTS, start=1):
        table.add_row(str(index), agent_name)
    console.print(table)


@app.command()
def validate_sample_data(
    file_name: str = typer.Option("defect_cases.csv", help="CSV file name inside data/raw")
) -> None:
    settings = get_settings()
    ensure_directories(settings)
    file_path = settings.raw_data_dir / file_name

    try:
        df = load_csv(file_path)
        validated_cases = validate_defect_case_dataframe(df)
        console.print("[bold green]Validation successful[/bold green]")
        console.print(f"Validated rows: [cyan]{len(validated_cases)}[/cyan]")
        console.print(f"File: [white]{file_path}[/white]")
    except (DataLoadError, SchemaValidationError) as exc:
        console.print(f"[bold red]Validation failed:[/bold red] {exc}")
        raise typer.Exit(code=1) from exc


@app.command()
def preprocess_data() -> None:
    output_path = run_batch_preprocessing()
    console.print("[bold green]Preprocessing completed[/bold green]")
    console.print(f"Saved file: [white]{output_path}[/white]")


@app.command()
def preview_processed_data(
    rows: int = typer.Option(5, help="Number of rows to preview")
) -> None:
    settings = get_settings()
    file_path = settings.raw_data_dir / "defect_cases.csv"
    df = load_csv(file_path)
    processed_df = preprocess_defect_cases(df)

    preview_df = processed_df.head(rows)
    table = Table(title="Processed Data Preview")
    preview_columns = [
        "case_id",
        "product_name",
        "combined_text_clean",
        "quantity_affected",
        "unit_cost",
        "word_count",
    ]

    for column in preview_columns:
        table.add_column(column, style="white")

    for _, row in preview_df.iterrows():
        table.add_row(*(str(row[col]) for col in preview_columns))

    console.print(table)


@app.command()
def train_baseline() -> None:
    result = train_baseline_classifier()
    table = Table(title="Baseline Training Result")
    table.add_column("Field", style="bold cyan")
    table.add_column("Value", style="white")
    for key, value in result.items():
        table.add_row(str(key), str(value))
    console.print(table)


@app.command()
def show_training_metrics() -> None:
    settings = get_settings()
    metrics_path = settings.models_dir / "defect_classifier_metrics.json"
    metrics = load_metrics(metrics_path)

    table = Table(title="Training Metrics")
    table.add_column("Metric", style="bold cyan")
    table.add_column("Value", style="white")
    table.add_row("accuracy", str(metrics.get("accuracy", "n/a")))
    table.add_row("macro avg precision", str(metrics.get("macro avg", {}).get("precision", "n/a")))
    table.add_row("macro avg recall", str(metrics.get("macro avg", {}).get("recall", "n/a")))
    table.add_row("macro avg f1-score", str(metrics.get("macro avg", {}).get("f1-score", "n/a")))
    console.print(table)


@app.command()
def build_rag_index() -> None:
    result = build_tfidf_index()
    table = Table(title="RAG Index Build Result")
    table.add_column("Field", style="bold cyan")
    table.add_column("Value", style="white")
    for key, value in result.items():
        table.add_row(str(key), str(value))
    console.print(table)


@app.command()
def predict_text(text: str = typer.Option(..., help="Free text defect description")) -> None:
    prediction = predict_defect_category_from_text(text)
    console.print(f"[bold green]Predicted category:[/bold green] [cyan]{prediction}[/cyan]")


@app.command()
def predict_sample_row(
    row_number: int = typer.Option(0, help="Zero-based row number from defect_cases.csv")
) -> None:
    settings = get_settings()
    file_path = settings.raw_data_dir / "defect_cases.csv"
    df = load_csv(file_path)

    if row_number < 0 or row_number >= len(df):
        console.print(f"[bold red]Invalid row_number:[/bold red] {row_number}")
        raise typer.Exit(code=1)

    row_dict = df.iloc[row_number].to_dict()
    prediction = predict_defect_category_from_case_row(row_dict)
    console.print(f"[bold green]Predicted category:[/bold green] [cyan]{prediction}[/cyan]")


@app.command()
def inspect_classification(
    row_number: int = typer.Option(0, help="Zero-based row number from defect_cases.csv")
) -> None:
    settings = get_settings()
    file_path = settings.raw_data_dir / "defect_cases.csv"
    df = load_csv(file_path)

    if row_number < 0 or row_number >= len(df):
        console.print(f"[bold red]Invalid row_number:[/bold red] {row_number}")
        raise typer.Exit(code=1)

    row_dict = df.iloc[row_number].to_dict()
    state = create_case_state(row_dict)

    intake = IntakeAgent()
    classification = ClassificationAgent()

    intake.run(state)
    result = classification.run(state)

    table = Table(title=f"Classification Result - {state.case_id}")
    table.add_column("Field", style="bold cyan")
    table.add_column("Value", style="white")

    for key, value in result.payload.items():
        table.add_row(str(key), str(value))

    if result.warnings:
        for idx, warning in enumerate(result.warnings, start=1):
            table.add_row(f"warning_{idx}", warning)

    console.print(table)


@app.command()
def inspect_enrichment(
    row_number: int = typer.Option(0, help="Zero-based row number from defect_cases.csv")
) -> None:
    settings = get_settings()
    file_path = settings.raw_data_dir / "defect_cases.csv"
    df = load_csv(file_path)

    if row_number < 0 or row_number >= len(df):
        console.print(f"[bold red]Invalid row_number:[/bold red] {row_number}")
        raise typer.Exit(code=1)

    row_dict = df.iloc[row_number].to_dict()
    state = create_case_state(row_dict)

    intake = IntakeAgent()
    enrichment = EnrichmentAgent()

    intake.run(state)
    result = enrichment.run(state)

    table = Table(title=f"Enrichment Result - {state.case_id}")
    table.add_column("Field", style="bold cyan")
    table.add_column("Value", style="white")

    for key, value in result.payload.items():
        table.add_row(str(key), str(value))

    console.print(table)


@app.command()
def inspect_severity(
    row_number: int = typer.Option(0, help="Zero-based row number from defect_cases.csv")
) -> None:
    settings = get_settings()
    file_path = settings.raw_data_dir / "defect_cases.csv"
    df = load_csv(file_path)

    if row_number < 0 or row_number >= len(df):
        console.print(f"[bold red]Invalid row_number:[/bold red] {row_number}")
        raise typer.Exit(code=1)

    row_dict = df.iloc[row_number].to_dict()
    state = create_case_state(row_dict)

    intake = IntakeAgent()
    enrichment = EnrichmentAgent()
    severity = SeverityAgent()

    intake.run(state)
    enrichment.run(state)
    result = severity.run(state)

    table = Table(title=f"Severity Result - {state.case_id}")
    table.add_column("Field", style="bold cyan")
    table.add_column("Value", style="white")

    for key, value in result.payload.items():
        if isinstance(value, list):
            table.add_row(str(key), ", ".join(str(v) for v in value))
        else:
            table.add_row(str(key), str(value))

    console.print(table)


@app.command()
def inspect_retrieval(
    row_number: int = typer.Option(0, help="Zero-based row number from defect_cases.csv")
) -> None:
    settings = get_settings()
    file_path = settings.raw_data_dir / "defect_cases.csv"
    df = load_csv(file_path)

    if row_number < 0 or row_number >= len(df):
        console.print(f"[bold red]Invalid row_number:[/bold red] {row_number}")
        raise typer.Exit(code=1)

    row_dict = df.iloc[row_number].to_dict()
    state = create_case_state(row_dict)

    intake = IntakeAgent()
    retrieval = RetrievalAgent()

    intake.run(state)
    result = retrieval.run(state)

    console.print(f"[bold green]Retrieval Result - {state.case_id}[/bold green]")
    console.print(f"Query: [cyan]{result.payload.get('query', '')}[/cyan]")
    console.print(f"Mode: [cyan]{result.payload.get('retrieval_mode', '')}[/cyan]")

    if result.warnings:
        for warning in result.warnings:
            console.print(f"[yellow]{warning}[/yellow]")

    items = result.payload.get("retrieved_items", [])
    if not items:
        console.print("[yellow]No chunks retrieved.[/yellow]")
        return

    for index, item in enumerate(items, start=1):
        table = Table(title=f"Retrieved Chunk {index}")
        table.add_column("Field", style="bold cyan")
        table.add_column("Value", style="white")
        table.add_row("doc_id", str(item.get("doc_id")))
        table.add_row("file_name", str(item.get("file_name")))
        table.add_row("chunk_id", str(item.get("chunk_id")))
        table.add_row("score", str(item.get("score")))
        table.add_row("retrieval_mode", str(item.get("retrieval_mode")))
        table.add_row("text", str(item.get("text")))
        console.print(table)


@app.command()
def inspect_root_cause(
    row_number: int = typer.Option(0, help="Zero-based row number from defect_cases.csv")
) -> None:
    settings = get_settings()
    file_path = settings.raw_data_dir / "defect_cases.csv"
    df = load_csv(file_path)

    if row_number < 0 or row_number >= len(df):
        console.print(f"[bold red]Invalid row_number:[/bold red] {row_number}")
        raise typer.Exit(code=1)

    row_dict = df.iloc[row_number].to_dict()
    state = create_case_state(row_dict)

    intake = IntakeAgent()
    enrichment = EnrichmentAgent()
    retrieval = RetrievalAgent()
    root_cause = RootCauseAgent()

    intake.run(state)
    enrichment.run(state)
    retrieval.run(state)
    result = root_cause.run(state)

    table = Table(title=f"Root Cause Result - {state.case_id}")
    table.add_column("Field", style="bold cyan")
    table.add_column("Value", style="white")

    for key, value in result.payload.items():
        if isinstance(value, list):
            table.add_row(str(key), " | ".join(str(v) for v in value))
        else:
            table.add_row(str(key), str(value))

    console.print(table)


@app.command()
def export_chunk_store_debug() -> None:
    output_path = save_chunk_store_debug()
    console.print("[bold green]Chunk store debug export completed[/bold green]")
    console.print(f"Saved file: [white]{output_path}[/white]")


@app.command()
def export_case_report(
    row_number: int = typer.Option(0, help="Zero-based row number from defect_cases.csv")
) -> None:
    settings = get_settings()
    file_path = settings.raw_data_dir / "defect_cases.csv"
    df = load_csv(file_path)

    if row_number < 0 or row_number >= len(df):
        console.print(f"[bold red]Invalid row_number:[/bold red] {row_number}")
        raise typer.Exit(code=1)

    row_dict = df.iloc[row_number].to_dict()
    result = run_case_pipeline_and_export(row_dict)

    table = Table(title=f"Exported Case Report - {result['case_id']}")
    table.add_column("Field", style="bold cyan")
    table.add_column("Value", style="white")
    table.add_row("json_path", result["json_path"])
    table.add_row("markdown_path", result["markdown_path"])
    console.print(table)


@app.command()
def run_batch_cases(
    limit: int = typer.Option(0, help="Optional limit of rows to process; 0 means all"),
    batch_name: str = typer.Option("sample", help="Batch output name"),
) -> None:
    result = run_batch_case_pipeline(
        file_name="defect_cases.csv",
        limit=limit if limit > 0 else None,
        batch_name=batch_name,
    )

    table = Table(title=f"Batch Case Run - {batch_name}")
    table.add_column("Field", style="bold cyan")
    table.add_column("Value", style="white")

    for key in ["total_cases", "json_path", "markdown_path"]:
        table.add_row(key, str(result[key]))

    console.print(table)

    category_table = Table(title="Predicted Category Counts")
    category_table.add_column("Category", style="bold cyan")
    category_table.add_column("Count", style="white")
    for key, value in result["predicted_category_counts"].items():
        category_table.add_row(str(key), str(value))
    console.print(category_table)

    severity_table = Table(title="Predicted Severity Counts")
    severity_table.add_column("Severity", style="bold cyan")
    severity_table.add_column("Count", style="white")
    for key, value in result["predicted_severity_counts"].items():
        severity_table.add_row(str(key), str(value))
    console.print(severity_table)


@app.command()
def run_sample_case(
    row_number: int = typer.Option(0, help="Zero-based row number from defect_cases.csv")
) -> None:
    settings = get_settings()
    file_path = settings.raw_data_dir / "defect_cases.csv"

    try:
        df = load_csv(file_path)

        if row_number < 0 or row_number >= len(df):
            console.print(f"[bold red]Invalid row_number:[/bold red] {row_number}")
            raise typer.Exit(code=1)

        row_dict = df.iloc[row_number].to_dict()
        state = create_case_state(row_dict)

        supervisor = SupervisorAgent()
        result = supervisor.run(state)

        console.print("[bold green]Supervisor workflow completed[/bold green]")
        console.print(f"Case ID: [cyan]{state.case_id}[/cyan]")
        console.print(f"Steps completed: [cyan]{result.payload['steps_completed']}[/cyan]")

        summary_table = Table(title="Final Summary")
        summary_table.add_column("Field", style="bold cyan")
        summary_table.add_column("Value", style="white")

        for key, value in result.payload["final_summary"].items():
            if isinstance(value, list):
                summary_table.add_row(str(key), ", ".join(str(v) for v in value))
            else:
                summary_table.add_row(str(key), str(value))

        console.print(summary_table)

        audit_table = Table(title="Audit Log")
        audit_table.add_column("Step", style="bold cyan")
        audit_table.add_column("Message", style="white")

        for index, entry in enumerate(state.audit_log, start=1):
            audit_table.add_row(str(index), entry)

        console.print(audit_table)

    except DataLoadError as exc:
        console.print(f"[bold red]Failed to load sample case:[/bold red] {exc}")
        raise typer.Exit(code=1) from exc


@app.command()
def record_case_feedback(
    case_id: str = typer.Option(..., "--case-id", help="Case ID"),
    corrected_category: str = typer.Option("", "--corrected-category", help="Correct defect category"),
    corrected_severity: str = typer.Option("", "--corrected-severity", help="Correct severity"),
    corrected_root_cause: str = typer.Option("", "--corrected-root-cause", help="Correct root cause"),
    notes: str = typer.Option("", "--notes", help="Optional notes"),
) -> None:
    path = record_feedback(
        case_id=case_id,
        corrected_category=corrected_category or None,
        corrected_severity=corrected_severity or None,
        corrected_root_cause=corrected_root_cause or None,
        notes=notes or None,
    )

    console.print("[bold green]Feedback recorded[/bold green]")
    console.print(f"File: [white]{path}[/white]")

@app.command()
def retrain_model() -> None:
    """
    Retrain classifier using feedback-enhanced dataset.
    """
    result = run_retraining_pipeline()

    table = Table(title="Retraining Result")
    table.add_column("Field", style="bold cyan")
    table.add_column("Value", style="white")

    for key, value in result.items():
        table.add_row(str(key), str(value))

    console.print(table)

if __name__ == "__main__":
    app()