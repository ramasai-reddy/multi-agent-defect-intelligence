from __future__ import annotations

import json
from pathlib import Path

from src.rag.vector_store import build_local_chunk_store
from src.utils.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


def save_chunk_store_debug(file_name: str = "chunk_store_debug.json") -> Path:
    """
    Save the current local chunk store to a JSON file for inspection.
    """
    settings = get_settings()
    settings.reports_dir.mkdir(parents=True, exist_ok=True)

    chunk_store = build_local_chunk_store()
    output_path = settings.reports_dir / file_name

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(chunk_store, f, indent=2)

    logger.info("Saved chunk store debug file to %s", output_path)
    return output_path