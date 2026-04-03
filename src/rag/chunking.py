from __future__ import annotations

from pathlib import Path


def load_text_file(file_path: str | Path) -> str:
    """
    Load a UTF-8 text or markdown file.
    """
    path = Path(file_path)
    return path.read_text(encoding="utf-8")


def split_text_into_chunks(
    text: str,
    chunk_size: int = 400,
    overlap: int = 50,
) -> list[str]:
    """
    Split text into overlapping character-based chunks.
    """
    normalized_text = str(text).strip()
    if not normalized_text:
        return []

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0")
    if overlap < 0:
        raise ValueError("overlap cannot be negative")
    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    chunks: list[str] = []
    start = 0
    text_length = len(normalized_text)

    while start < text_length:
        end = min(start + chunk_size, text_length)
        chunk = normalized_text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        if end == text_length:
            break

        start = end - overlap

    return chunks


def chunk_document(
    file_path: str | Path,
    chunk_size: int = 400,
    overlap: int = 50,
) -> list[dict]:
    """
    Read a document and return chunk records with metadata.
    """
    path = Path(file_path)
    text = load_text_file(path)
    chunks = split_text_into_chunks(text, chunk_size=chunk_size, overlap=overlap)

    return [
        {
            "doc_id": path.stem,
            "file_name": path.name,
            "chunk_id": f"{path.stem}_chunk_{index}",
            "text": chunk,
        }
        for index, chunk in enumerate(chunks, start=1)
    ]