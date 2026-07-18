"""Ingest documents: chunk, embed, and store in local SQLite."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from support_system.chunking import chunk_text
from support_system.config import CHUNK_OVERLAP, CHUNK_SIZE, DATA_DIR, EMBEDDING_MODEL
from support_system.db import clear_knowledge, init_schema, insert_chunk
from support_system.embedding import embed_text, health_check


def load_documents(data_dir: Path) -> list[tuple[str, str]]:
    """Return (source_file, content) pairs for all .txt and .md files."""
    docs: list[tuple[str, str]] = []
    for pattern in ("*.txt", "*.md"):
        for path in sorted(data_dir.glob(pattern)):
            docs.append((path.name, path.read_text(encoding="utf-8")))
    return docs


def ingest(data_dir: Path) -> int:
    if not health_check():
        print("Error: Ollama is not reachable. Start Ollama and run:")
        print(f"  ollama pull {EMBEDDING_MODEL}")
        sys.exit(1)

    docs = load_documents(data_dir)
    if not docs:
        print(f"No .txt or .md files found in {data_dir}")
        sys.exit(1)

    init_schema()
    total_rows = 0

    for source_file, content in docs:
        chunks = chunk_text(content, CHUNK_SIZE, CHUNK_OVERLAP)
        print(f"{source_file}: {len(chunks)} chunk(s)")

        for i, chunk in enumerate(chunks, start=1):
            print(f"  Embedding chunk {i}/{len(chunks)}...")
            vector = embed_text(chunk)
            insert_chunk(chunk, source_file, vector)
            total_rows += 1

    return total_rows


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Ingest documents into the local SQLite knowledge base"
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path(DATA_DIR),
        help="Directory containing .txt/.md files",
    )
    parser.add_argument(
        "--clear",
        action="store_true",
        help="Clear knowledge_chunks before ingesting",
    )
    args = parser.parse_args()

    if args.clear:
        clear_knowledge()
        print("Cleared knowledge_chunks table.")

    total = ingest(args.data_dir)
    print(f"Done. Inserted {total} row(s).")


if __name__ == "__main__":
    main()
