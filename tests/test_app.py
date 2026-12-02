"""Pytest suite for DevTrack (includes core tests and Lab 3 debugging exercises)."""

from __future__ import annotations

import pytest

from app import create_app


@pytest.fixture()
def client(tmp_path):
    db_file = tmp_path / "test_devtrack.db"
    app = create_app(db_path=str(db_file), seed=True)
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


@pytest.fixture()
def empty_client(tmp_path):
    db_file = tmp_path / "empty_devtrack.db"
    app = create_app(db_path=str(db_file), seed=False)
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_health_endpoint(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "ok", "app": "devtrack"}


def test_index_renders_seeded_tasks(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"DevTrack" in res.data
    assert b"Explore codebase with Gemini CLI" in res.data


def test_create_update_delete_task_lifecycle(client):
    # Create
    create_res = client.post(
        "/api/tasks",
        json={"title": "Practice @file references", "priority": "high"},
    )
    assert create_res.status_code == 201
    task_id = create_res.get_json()["task"]["id"]

    # Update
    patch_res = client.patch(f"/api/tasks/{task_id}", json={"status": "done"})
    assert patch_res.status_code == 200
    assert patch_res.get_json()["task"]["status"] == "done"

    # Delete
    del_res = client.delete(f"/api/tasks/{task_id}")
    assert del_res.status_code == 200
    assert del_res.get_json()["deleted"] is True


# ---------------------------------------------------------------------------
# Lab 3 Exercises: These 3 tests fail initially. Use Gemini CLI to fix them!
# ---------------------------------------------------------------------------


def test_bug1_filter_by_status_and_search_query(client):
    """Lab 3 Bug 1: Combining `status` and `q` should apply BOTH filters."""
    res = client.get("/api/tasks?status=todo&q=validation")
    assert res.status_code == 200
    tasks = res.get_json()["tasks"]
    assert len(tasks) == 1
    assert "validation" in tasks[0]["title"].lower()


def test_bug2_reject_whitespace_title_and_invalid_status(client):
    """Lab 3 Bug 2: Reject whitespace-only titles and invalid status values."""
    bad_title = client.post("/api/tasks", json={"title": "   "})
    assert bad_title.status_code == 400

    bad_status = client.post("/api/tasks", json={"title": "Valid", "status": "archived"})
    assert bad_status.status_code == 400


def test_bug3_stats_on_empty_database(empty_client):
    """Lab 3 Bug 3: /api/stats must return 0.0% completion instead of crashing."""
    res = empty_client.get("/api/stats")
    assert res.status_code == 200
    data = res.get_json()
    assert data["total"] == 0
    assert data["completion_rate"] == 0.0
