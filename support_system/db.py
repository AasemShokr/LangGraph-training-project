"""SQLite helpers for knowledge chunks and support tickets."""

from __future__ import annotations

import json
import sqlite3
from typing import Any

from support_system.config import DB_PATH


def get_connection() -> sqlite3.Connection:
    """Open a SQLite connection with row access by column name."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_schema() -> None:
    """Create knowledge_chunks and tickets tables if they do not exist."""
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS knowledge_chunks (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              content TEXT NOT NULL,
              source_file TEXT NOT NULL,
              embedding TEXT NOT NULL,
              created_at TEXT NOT NULL DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS tickets (
              ticket_id TEXT PRIMARY KEY,
              customer_id TEXT NOT NULL,
              complaint_text TEXT NOT NULL,
              status TEXT NOT NULL DEFAULT 'Open',
              admin_reply TEXT NOT NULL DEFAULT 'None',
              created_at TEXT NOT NULL DEFAULT (datetime('now'))
            );
            """
        )
        conn.commit()


def clear_knowledge() -> None:
    """Delete all rows from knowledge_chunks (tickets are left alone)."""
    init_schema()
    with get_connection() as conn:
        conn.execute("DELETE FROM knowledge_chunks")
        conn.commit()


def insert_chunk(content: str, source_file: str, embedding: list[float]) -> None:
    """Insert one embedded chunk into the knowledge base."""
    init_schema()
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO knowledge_chunks (content, source_file, embedding)
            VALUES (?, ?, ?)
            """,
            (content, source_file, json.dumps(embedding)),
        )
        conn.commit()


def fetch_all_chunks() -> list[dict[str, Any]]:
    """Return all knowledge chunks with parsed embedding vectors."""
    init_schema()
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, content, source_file, embedding FROM knowledge_chunks"
        ).fetchall()

    chunks: list[dict[str, Any]] = []
    for row in rows:
        chunks.append(
            {
                "id": row["id"],
                "content": row["content"],
                "source_file": row["source_file"],
                "embedding": json.loads(row["embedding"]),
            }
        )
    return chunks


def create_ticket(
    ticket_id: str,
    customer_id: str,
    complaint_text: str,
) -> dict[str, Any]:
    """Insert a new Open ticket and return its payload."""
    init_schema()
    payload = {
        "ticket_id": ticket_id,
        "customer_id": customer_id,
        "complaint_text": complaint_text,
        "status": "Open",
        "admin_reply": "None",
    }
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO tickets (
              ticket_id, customer_id, complaint_text, status, admin_reply
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                payload["ticket_id"],
                payload["customer_id"],
                payload["complaint_text"],
                payload["status"],
                payload["admin_reply"],
            ),
        )
        conn.commit()
    return payload


def list_tickets(status: str | None = None) -> list[dict[str, Any]]:
    """Return tickets, optionally filtered by status."""
    init_schema()
    with get_connection() as conn:
        if status is None:
            rows = conn.execute(
                """
                SELECT ticket_id, customer_id, complaint_text, status,
                       admin_reply, created_at
                FROM tickets
                ORDER BY created_at DESC
                """
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT ticket_id, customer_id, complaint_text, status,
                       admin_reply, created_at
                FROM tickets
                WHERE status = ?
                ORDER BY created_at DESC
                """,
                (status,),
            ).fetchall()

    return [dict(row) for row in rows]


def reply_to_ticket(ticket_id: str, reply: str) -> dict[str, Any] | None:
    """Set admin_reply and mark the ticket Resolved. Returns None if missing."""
    init_schema()
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT ticket_id, customer_id, complaint_text, status,
                   admin_reply, created_at
            FROM tickets
            WHERE ticket_id = ?
            """,
            (ticket_id,),
        ).fetchone()
        if row is None:
            return None

        conn.execute(
            """
            UPDATE tickets
            SET admin_reply = ?, status = 'Resolved'
            WHERE ticket_id = ?
            """,
            (reply, ticket_id),
        )
        conn.commit()

        updated = conn.execute(
            """
            SELECT ticket_id, customer_id, complaint_text, status,
                   admin_reply, created_at
            FROM tickets
            WHERE ticket_id = ?
            """,
            (ticket_id,),
        ).fetchone()

    return dict(updated) if updated else None
