from __future__ import annotations

import sys
from pathlib import Path

# Add project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.ml.train_classifier import train_baseline_classifier
from src.pipelines.batch_case_pipeline import run_batch_case_pipeline
from src.pipelines.case_pipeline import run_case_pipeline_and_export
from src.rag.indexing import build_tfidf_index
from src.services.file_service import load_csv
from src.utils.config import get_settings


def main() -> None:
    settings = get_settings()

    print("Training baseline classifier...")
    train_baseline_classifier()

    print("Building RAG index...")
    build_tfidf_index()

    print("Loading sample cases...")
    df = load_csv(settings.raw_data_dir / "defect_cases.csv")

    print("Exporting one case report...")
    first_case = df.iloc[0].to_dict()
    case_result = run_case_pipeline_and_export(first_case)
    print(case_result)

    print("Exporting batch report...")
    batch_result = run_batch_case_pipeline(limit=5, batch_name="demo_assets")
    print(batch_result)

    demo_note = PROJECT_ROOT / "demo" / "generated_assets_note.txt"
    demo_note.write_text(
        "Demo assets generated successfully.\n"
        f"Single case JSON: {case_result['json_path']}\n"
        f"Single case Markdown: {case_result['markdown_path']}\n"
        f"Batch JSON: {batch_result['json_path']}\n"
        f"Batch Markdown: {batch_result['markdown_path']}\n",
        encoding="utf-8",
    )

    print(f"Wrote demo note to {demo_note}")


if __name__ == "__main__":
    main()