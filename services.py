"""Business logic, validation, and statistics helpers for DevTrack."""

from __future__ import annotations

from typing import Any

VALID_STATUSES = {"todo", "in_progress", "done"}
VALID_PRIORITIES = {"low", "medium", "high"}


def validate_task_payload(payload: dict[str, Any], partial: bool = False) -> tuple[bool, str | None]:
    """Validate incoming task data for create or update requests.

    Returns (is_valid, error_message).
    """
    if not isinstance(payload, dict):
        return False, "Request body must be a JSON object."

    if not partial or "title" in payload:
        title = payload.get("title")
        # INTENTIONAL BUG (Lab 3 - Bug 2a): Missing .strip() allows whitespace-only titles.
        if not isinstance(title, str) or not title:
            return False, "Task title is required."

    # INTENTIONAL BUG (Lab 3 - Bug 2b): Status validation is missing on updates/creates.
    priority = payload.get("priority")
    if priority is not None and priority not in VALID_PRIORITIES:
        return False, f"Invalid priority '{priority}'. Must be one of: {', '.join(sorted(VALID_PRIORITIES))}."

    return True, None


def calculate_stats(tasks: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute summary counts and completion percentage for a list of tasks."""
    total = len(tasks)
    todo_count = sum(1 for t in tasks if t.get("status") == "todo")
    in_progress_count = sum(1 for t in tasks if t.get("status") == "in_progress")
    done_count = sum(1 for t in tasks if t.get("status") == "done")

    # INTENTIONAL BUG (Lab 3 - Bug 3): Raises ZeroDivisionError when tasks list is empty.
    completion_rate = round((done_count / total) * 100, 1)

    return {
        "total": total,
        "todo": todo_count,
        "in_progress": in_progress_count,
        "done": done_count,
        "completion_rate": completion_rate,
    }
