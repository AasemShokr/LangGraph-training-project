"""Shared configuration for the support system."""

from __future__ import annotations

import os
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = PACKAGE_DIR.parent
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = PACKAGE_DIR / "support.db"

EMBEDDING_MODEL = "embeddinggemma"
CHAT_MODEL = "gemma4:31b-cloud"
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

CHUNK_SIZE = 300
CHUNK_OVERLAP = 100
TOP_K = 2
CHAT_TEMPERATURE = 0.3
