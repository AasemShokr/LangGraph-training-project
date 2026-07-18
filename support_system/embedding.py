"""Ollama /api/embed wrapper for embeddinggemma and vector similarity helpers."""

from __future__ import annotations

import math

import requests

from support_system.config import EMBEDDING_MODEL, OLLAMA_BASE_URL


def health_check() -> bool:
    """Return True if Ollama is reachable."""
    try:
        response = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        return response.status_code == 200
    except requests.RequestException:
        return False


def embed_text(text: str) -> list[float]:
    """Embed a single text string via Ollama /api/embed."""
    payload = {"model": EMBEDDING_MODEL, "input": text}
    response = requests.post(
        f"{OLLAMA_BASE_URL}/api/embed",
        json=payload,
        timeout=120,
    )
    if not response.ok:
        raise RuntimeError(f"Ollama embedding failed: {response.text}")

    data = response.json()
    embeddings = data.get("embeddings", [])
    if not embeddings:
        raise ValueError("Ollama returned no embeddings")
    return [float(v) for v in embeddings[0]]


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """Cosine similarity between two equal-length embedding vectors."""
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)
