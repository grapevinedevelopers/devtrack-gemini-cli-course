"""SQLite database helpers for the DevTrack Study & Task Hub."""

from __future__ import annotations

import os
import sqlite3
from typing import Any

DEFAULT_DB_PATH = os.path.join(os.path.dirname(__file__), "devtrack.db")

SEED_TASKS: list[tuple[str, str, str, str]] = [
    (
        "Explore codebase with Gemini CLI",
        "Use @app.py and @db.py in gemini-cli to trace how tasks are stored and rendered.",
        "done",
        "high",
    ),
    (
        "Inspect GEMINI.md project memory",
        "Read GEMINI.md and ask gemini-cli what coding conventions this repo follows.",
        "in_progress",
        "high",
    ),
    (
        "Fix combined status + search filter bug",
        "Lab 3 Bug 1: Filtering by both status and search query ignores the search query.",
        "todo",
        "medium",
    ),
    (
        "Add whitespace & status validation",
        "Lab 3 Bug 2: Reject whitespace-only titles and invalid task statuses.",
        "todo",
        "medium",
    ),
    (
        "Guard empty database stats calculation",
        "Lab 3 Bug 3: Deleting all tasks causes a ZeroDivisionError in stats.",
        "todo",
        "low",
    ),
]


def get_connection(db_path: str | None = None) -> sqlite3.Connection:
    """Return a SQLite connection with row_factory configured."""
    path = db_path or os.environ.get("DEVTRACK_DB_PATH", DEFAULT_DB_PATH)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str | None = None, seed: bool = True) -> None:
    """Create the tasks table if needed and optionally seed sample rows."""
    with get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'todo',
                priority TEXT NOT NULL DEFAULT 'medium',
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """
        )
        if seed:
            count = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
            if count == 0:
                conn.executemany(
                    "INSERT INTO tasks (title, description, status, priority) VALUES (?, ?, ?, ?)",
                    SEED_TASKS,
                )
        conn.commit()


def row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    """Convert a sqlite3.Row into a plain dictionary."""
    return dict(row)


def list_tasks(
    status: str | None = None,
    query: str | None = None,
    db_path: str | None = None,
) -> list[dict[str, Any]]:
    """Return tasks filtered by optional status and search query."""
    sql = "SELECT id, title, description, status, priority, created_at FROM tasks"
    clauses: list[str] = []
    params: list[Any] = []

    if status and status != "all":
        clauses.append("status = ?")
        params.append(status)
    # INTENTIONAL BUG (Lab 3 - Bug 1): `elif` skips the search query whenever `status` is set.
    elif query:
        like_term = f"%{query.strip()}%"
        clauses.append("(LOWER(title) LIKE LOWER(?) OR LOWER(description) LIKE LOWER(?))")
        params.extend([like_term, like_term])

    if clauses:
        sql += " WHERE " + " AND ".join(clauses)

    sql += " ORDER BY id DESC"

    with get_connection(db_path) as conn:
        rows = conn.execute(sql, params).fetchall()
    return [row_to_dict(r) for r in rows]


def get_task(task_id: int, db_path: str | None = None) -> dict[str, Any] | None:
    """Fetch a single task by ID, or None if not found."""
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT id, title, description, status, priority, created_at FROM tasks WHERE id = ?",
            (task_id,),
        ).fetchone()
    return row_to_dict(row) if row else None


def create_task(
    title: str,
    description: str = "",
    status: str = "todo",
    priority: str = "medium",
    db_path: str | None = None,
) -> dict[str, Any]:
    """Insert a new task and return the created record."""
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            "INSERT INTO tasks (title, description, status, priority) VALUES (?, ?, ?, ?)",
            (title, description, status, priority),
        )
        conn.commit()
        new_id = cursor.lastrowid
    created = get_task(int(new_id), db_path=db_path)
    assert created is not None
    return created


def update_task(
    task_id: int,
    fields: dict[str, Any],
    db_path: str | None = None,
) -> dict[str, Any] | None:
    """Update allowed fields on a task and return the updated record."""
    allowed = {"title", "description", "status", "priority"}
    updates = {k: v for k, v in fields.items() if k in allowed}
    if not updates:
        return get_task(task_id, db_path=db_path)

    set_clause = ", ".join(f"{col} = ?" for col in updates)
    params = list(updates.values()) + [task_id]

    with get_connection(db_path) as conn:
        conn.execute(f"UPDATE tasks SET {set_clause} WHERE id = ?", params)
        conn.commit()
    return get_task(task_id, db_path=db_path)


def delete_task(task_id: int, db_path: str | None = None) -> bool:
    """Delete a task by ID. Returns True if a row was deleted."""
    with get_connection(db_path) as conn:
        cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()
        return cursor.rowcount > 0
