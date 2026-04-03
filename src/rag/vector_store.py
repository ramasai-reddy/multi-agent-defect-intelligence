from __future__ import annotations

from pathlib import Path
from typing import Any

from src.rag.chunking import chunk_document
from src.utils.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


def get_knowledge_base_files() -> list[Path]:
    """
    Return markdown/text files from the knowledge base directory.
    """
    settings = get_settings()
    kb_dir = settings.knowledge_base_dir

    files = sorted(
        [
            path
            for path in kb_dir.iterdir()
            if path.is_file() and path.suffix.lower() in {".md", ".txt"}
        ]
    )
    return files


def build_local_chunk_store() -> list[dict[str, Any]]:
    """
    Build a simple in-memory chunk store from local knowledge base docs.
    """
    files = get_knowledge_base_files()
    chunk_store: list[dict[str, Any]] = []

    for file_path in files:
        chunks = chunk_document(file_path)
        chunk_store.extend(chunks)

    logger.info(
        "Built local chunk store | docs=%s chunks=%s",
        len(files),
        len(chunk_store),
    )
    return chunk_store