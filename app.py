"""Flask web application for DevTrack — Gemini CLI Course Demo App."""

from __future__ import annotations

import os
from typing import Any

from flask import Flask, jsonify, render_template, request

import db
import services


def create_app(db_path: str | None = None, seed: bool = True) -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config["DB_PATH"] = db_path or os.environ.get("DEVTRACK_DB_PATH", db.DEFAULT_DB_PATH)

    db.init_db(db_path=app.config["DB_PATH"], seed=seed)

    def _db_path() -> str:
        return str(app.config["DB_PATH"])

    @app.get("/")
    def index() -> str:
        status = request.args.get("status", "all")
        query = request.args.get("q", "").strip()
        tasks = db.list_tasks(status=status, query=query or None, db_path=_db_path())
        all_tasks = db.list_tasks(db_path=_db_path())
        stats = services.calculate_stats(all_tasks)
        return render_template(
            "index.html",
            tasks=tasks,
            stats=stats,
            active_status=status,
            search_query=query,
        )

    @app.get("/api/health")
    def health() -> tuple[Any, int]:
        return jsonify({"status": "ok", "app": "devtrack"}), 200

    @app.get("/api/tasks")
    def api_list_tasks() -> tuple[Any, int]:
        status = request.args.get("status")
        query = request.args.get("q")
        tasks = db.list_tasks(status=status, query=query, db_path=_db_path())
        return jsonify({"tasks": tasks, "count": len(tasks)}), 200

    @app.post("/api/tasks")
    def api_create_task() -> tuple[Any, int]:
        payload = request.get_json(silent=True) or {}
        is_valid, error = services.validate_task_payload(payload, partial=False)
        if not is_valid:
            return jsonify({"error": error}), 400

        task = db.create_task(
            title=payload["title"].strip(),
            description=str(payload.get("description", "")).strip(),
            status=payload.get("status", "todo"),
            priority=payload.get("priority", "medium"),
            db_path=_db_path(),
        )
        return jsonify({"task": task}), 201

    @app.patch("/api/tasks/<int:task_id>")
    def api_update_task(task_id: int) -> tuple[Any, int]:
        existing = db.get_task(task_id, db_path=_db_path())
        if existing is None:
            return jsonify({"error": f"Task {task_id} not found."}), 404

        payload = request.get_json(silent=True) or {}
        is_valid, error = services.validate_task_payload(payload, partial=True)
        if not is_valid:
            return jsonify({"error": error}), 400

        updated = db.update_task(task_id, payload, db_path=_db_path())
        return jsonify({"task": updated}), 200

    @app.delete("/api/tasks/<int:task_id>")
    def api_delete_task(task_id: int) -> tuple[Any, int]:
        deleted = db.delete_task(task_id, db_path=_db_path())
        if not deleted:
            return jsonify({"error": f"Task {task_id} not found."}), 404
        return jsonify({"deleted": True, "id": task_id}), 200

    @app.get("/api/stats")
    def api_stats() -> tuple[Any, int]:
        all_tasks = db.list_tasks(db_path=_db_path())
        stats = services.calculate_stats(all_tasks)
        return jsonify(stats), 200

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(debug=True, port=5000)
