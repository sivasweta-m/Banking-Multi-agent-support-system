"""SQLite persistence for support tickets and agent execution logs."""
from __future__ import annotations

import random
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any, Iterator

import pandas as pd

from .config import DB_PATH, ensure_data_directory


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    ensure_data_directory()
    conn = sqlite3.connect(str(DB_PATH), timeout=15)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def initialize_database() -> None:
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS support_tickets (
                ticket_id INTEGER PRIMARY KEY,
                customer_name TEXT NOT NULL,
                issue TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS agent_logs (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                customer_name TEXT,
                user_message TEXT,
                classification TEXT,
                agent TEXT,
                ticket_number INTEGER,
                status TEXT,
                response TEXT,
                prompt_trace TEXT,
                ticket_action TEXT,
                success INTEGER NOT NULL DEFAULT 1,
                error_message TEXT
            )
        """)


def generate_ticket_number() -> int:
    """Generate a unique six-digit ticket number."""
    with get_connection() as conn:
        for _ in range(100):
            ticket_number = random.randint(100000, 999999)
            exists = conn.execute(
                "SELECT 1 FROM support_tickets WHERE ticket_id = ?",
                (ticket_number,),
            ).fetchone()
            if exists is None:
                return ticket_number
    raise RuntimeError("Unable to generate a unique ticket number.")


def create_ticket(customer_name: str, issue: str) -> int:
    ticket_number = generate_ticket_number()
    created_at = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO support_tickets
                (ticket_id, customer_name, issue, status, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (ticket_number, customer_name, issue, "Unresolved", created_at),
        )
    return ticket_number


def get_ticket(ticket_number: int) -> dict[str, Any] | None:
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT ticket_id, customer_name, issue, status, created_at
            FROM support_tickets WHERE ticket_id = ?
            """,
            (ticket_number,),
        ).fetchone()
    return dict(row) if row else None


def get_all_tickets() -> pd.DataFrame:
    with get_connection() as conn:
        return pd.read_sql_query(
            """
            SELECT ticket_id, customer_name, issue, status, created_at
            FROM support_tickets ORDER BY created_at DESC
            """,
            conn,
        )


def save_agent_log(
    customer_name: str,
    user_message: str,
    classification: str | None = None,
    agent: str | None = None,
    ticket_number: int | None = None,
    status: str | None = None,
    response: str | None = None,
    prompt_trace: str | None = None,
    ticket_action: str | None = None,
    success: bool = True,
    error_message: str | None = None,
) -> None:
    timestamp = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO agent_logs (
                timestamp, customer_name, user_message, classification, agent,
                ticket_number, status, response, prompt_trace, ticket_action,
                success, error_message
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                timestamp, customer_name, user_message, classification, agent,
                ticket_number, status, response, prompt_trace, ticket_action,
                1 if success else 0, error_message,
            ),
        )


def get_agent_logs() -> pd.DataFrame:
    with get_connection() as conn:
        return pd.read_sql_query(
            """
            SELECT timestamp, customer_name, user_message, classification, agent,
                   ticket_number, status, response, prompt_trace, ticket_action,
                   success, error_message
            FROM agent_logs ORDER BY log_id DESC
            """,
            conn,
        )
