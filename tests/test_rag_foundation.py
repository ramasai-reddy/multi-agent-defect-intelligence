from __future__ import annotations

from src.rag.chunking import split_text_into_chunks
from src.rag.retrieval import retrieve_relevant_chunks, score_chunk
from src.rag.vector_store import build_local_chunk_store


def test_split_text_into_chunks() -> None:
    text = "A " * 300
    chunks = split_text_into_chunks(text, chunk_size=100, overlap=20)

    assert len(chunks) >= 2
    assert all(isinstance(chunk, str) for chunk in chunks)


def test_score_chunk_positive_match() -> None:
    query = "torn packaging missing accessory"
    chunk = "Packaging issues and missing accessory events require QA review."
    score = score_chunk(query, chunk)

    assert score > 0


def test_build_local_chunk_store() -> None:
    chunk_store = build_local_chunk_store()

    assert len(chunk_store) > 0
    assert "doc_id" in chunk_store[0]
    assert "text" in chunk_store[0]


def test_retrieve_relevant_chunks() -> None:
    results = retrieve_relevant_chunks("expired product on shelf", top_k=2)

    assert len(results) >= 1
    assert "score" in results[0]
    assert results[0]["score"] > 0