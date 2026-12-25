"""Ingest Markdown historical sources into the existing pgvector tables."""
from __future__ import annotations

import argparse
from pathlib import Path

import yaml
from sqlalchemy import select
from sqlalchemy.orm import Session
from transformers import AutoTokenizer

from app.config import settings
from app.db import SessionLocal
from app.models import Chunk, Source
from app.services.embeddings import LocalEmbeddingService

DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "sources"
MAX_TOKENS = 400
OVERLAP_TOKENS = 50


def parse_markdown(path: Path) -> tuple[dict[str, str], str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n") and not text.startswith("---\r\n"):
        raise ValueError(f"{path}: expected YAML front matter")
    _, frontmatter, body = text.split("---", 2)
    metadata = yaml.safe_load(frontmatter) or {}
    required = ("title", "url", "city", "source_type")
    missing = [key for key in required if not isinstance(metadata.get(key), str) or not metadata[key].strip()]
    if missing:
        raise ValueError(f"{path}: missing front matter fields: {', '.join(missing)}")
    body = body.strip()
    if not body:
        raise ValueError(f"{path}: source body is empty")
    return metadata, body


def chunk_text(text: str, tokenizer, max_tokens: int = MAX_TOKENS, overlap: int = OVERLAP_TOKENS) -> list[str]:
    token_ids = tokenizer.encode(text, add_special_tokens=False)
    chunks: list[str] = []
    step = max_tokens - overlap
    if step <= 0:
        raise ValueError("max_tokens must be greater than overlap")
    for start in range(0, len(token_ids), step):
        piece = token_ids[start : start + max_tokens]
        if not piece:
            break
        chunks.append(tokenizer.decode(piece, skip_special_tokens=True).strip())
        if start + max_tokens >= len(token_ids):
            break
    return [chunk for chunk in chunks if chunk]


def ingest_file(path: Path, db: Session, tokenizer, embeddings: LocalEmbeddingService) -> int:
    metadata, body = parse_markdown(path)
    source = db.scalar(select(Source).where(Source.url == metadata["url"], Source.city == metadata["city"]))
    if source is None:
        source = Source(title=metadata["title"], url=metadata["url"], city=metadata["city"], source_type=metadata["source_type"])
        db.add(source)
        db.flush()
    else:
        source.title = metadata["title"]
        source.source_type = metadata["source_type"]

    contents = [f"passage: {part}" for part in chunk_text(body, tokenizer)]
    existing = db.scalars(select(Chunk).where(Chunk.source_id == source.id).order_by(Chunk.created_at, Chunk.id)).all()
    if sorted(chunk.content for chunk in existing) == sorted(contents) and all(chunk.embedding is not None for chunk in existing):
        return 0
    for chunk in existing:
        db.delete(chunk)
    vectors = embeddings.encode(contents, kind="passage") if contents else []
    db.add_all([Chunk(source_id=source.id, content=content, embedding=vector) for content, vector in zip(contents, vectors)])
    db.flush()
    return len(contents)


def ingest_directory(directory: Path = DATA_DIR) -> int:
    tokenizer = AutoTokenizer.from_pretrained(settings.embedding_model)
    embeddings = LocalEmbeddingService()
    files = sorted(directory.glob("*.md"))
    total = 0
    with SessionLocal() as db:
        try:
            for path in files:
                total += ingest_file(path, db, tokenizer, embeddings)
            db.commit()
        except Exception:
            db.rollback()
            raise
    return total


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", type=Path, default=DATA_DIR)
    args = parser.parse_args()
    print(f"Stored {ingest_directory(args.directory)} new or refreshed chunks.")
