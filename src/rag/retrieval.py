from __future__ import annotations

from collections import Counter
from typing import Any

from sklearn.metrics.pairwise import linear_kernel

from src.rag.indexing import load_tfidf_index
from src.rag.vector_store import build_local_chunk_store


def _tokenize(text: str) -> list[str]:
    return [token for token in str(text).lower().split() if token.strip()]


def score_chunk(query: str, chunk_text: str) -> int:
    """
    Basic keyword overlap score used as fallback retrieval.
    """
    query_tokens = _tokenize(query)
    chunk_tokens = _tokenize(chunk_text)

    if not query_tokens or not chunk_tokens:
        return 0

    query_counter = Counter(query_tokens)
    chunk_counter = Counter(chunk_tokens)

    score = 0
    for token, count in query_counter.items():
        score += min(count, chunk_counter.get(token, 0))

    return score


def retrieve_relevant_chunks(
    query: str,
    top_k: int = 3,
) -> list[dict[str, Any]]:
    """
    Fallback retrieval using local keyword overlap.
    """
    chunk_store = build_local_chunk_store()
    scored_results: list[dict[str, Any]] = []

    for chunk in chunk_store:
        score = score_chunk(query, chunk["text"])
        if score > 0:
            scored_results.append(
                {
                    **chunk,
                    "score": score,
                    "retrieval_mode": "keyword_overlap",
                }
            )

    scored_results.sort(key=lambda item: item["score"], reverse=True)
    return scored_results[:top_k]


def retrieve_relevant_chunks_indexed(
    query: str,
    top_k: int = 3,
) -> list[dict[str, Any]]:
    """
    Retrieve top chunks using persisted TF-IDF cosine similarity.
    """
    if not str(query).strip():
        return []

    index_data = load_tfidf_index()
    vectorizer = index_data["vectorizer"]
    matrix = index_data["matrix"]
    metadata = index_data["metadata"]

    query_vector = vectorizer.transform([query])
    similarities = linear_kernel(query_vector, matrix).flatten()

    ranked_indices = similarities.argsort()[::-1]
    results: list[dict[str, Any]] = []

    for idx in ranked_indices:
        score = float(similarities[idx])
        if score <= 0:
            continue

        item = metadata[idx].copy()
        item["score"] = round(score, 6)
        item["retrieval_mode"] = "tfidf_index"
        results.append(item)

        if len(results) >= top_k:
            break

    return results