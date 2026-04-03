from __future__ import annotations

import json
import pickle
from pathlib import Path
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer

from src.rag.vector_store import build_local_chunk_store
from src.utils.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

INDEX_FILE_NAME = "rag_tfidf_index.pkl"
METADATA_FILE_NAME = "rag_chunk_metadata.json"


def get_index_paths() -> tuple[Path, Path]:
    settings = get_settings()
    settings.vectorstore_dir.mkdir(parents=True, exist_ok=True)

    index_path = settings.vectorstore_dir / INDEX_FILE_NAME
    metadata_path = settings.vectorstore_dir / METADATA_FILE_NAME
    return index_path, metadata_path


def build_tfidf_index() -> dict[str, Any]:
    """
    Build and persist a TF-IDF index over local chunked knowledge-base docs.
    """
    chunk_store = build_local_chunk_store()
    if not chunk_store:
        raise ValueError("No knowledge-base chunks found to index.")

    documents = [item["text"] for item in chunk_store]

    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1)
    matrix = vectorizer.fit_transform(documents)

    index_path, metadata_path = get_index_paths()

    with open(index_path, "wb") as f:
        pickle.dump(
            {
                "vectorizer": vectorizer,
                "matrix": matrix,
            },
            f,
        )

    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(chunk_store, f, indent=2)

    logger.info(
        "Built TF-IDF retrieval index | chunks=%s | index=%s | metadata=%s",
        len(chunk_store),
        index_path,
        metadata_path,
    )

    return {
        "index_path": str(index_path),
        "metadata_path": str(metadata_path),
        "chunk_count": len(chunk_store),
        "feature_count": int(matrix.shape[1]),
    }


def load_tfidf_index() -> dict[str, Any]:
    """
    Load the persisted TF-IDF index and metadata.
    """
    index_path, metadata_path = get_index_paths()

    if not index_path.exists():
        raise FileNotFoundError(
            f"Index file not found: {index_path}. Run 'python run.py build-rag-index' first."
        )

    if not metadata_path.exists():
        raise FileNotFoundError(
            f"Metadata file not found: {metadata_path}. Run 'python run.py build-rag-index' first."
        )

    with open(index_path, "rb") as f:
        index_data = pickle.load(f)

    with open(metadata_path, "r", encoding="utf-8") as f:
        metadata = json.load(f)

    return {
        "vectorizer": index_data["vectorizer"],
        "matrix": index_data["matrix"],
        "metadata": metadata,
    }