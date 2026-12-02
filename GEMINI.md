# DevTrack — Gemini CLI Project Memory (`GEMINI.md`)

## Project Overview
DevTrack is a lightweight Flask + SQLite web application designed as a hands-on teaching sandbox for **Gemini CLI**.

## Architecture
- `app.py`: Flask application factory (`create_app`) and HTTP routes (HTML + JSON API).
- `db.py`: SQLite connection helpers, schema initialization, seed data, and CRUD queries.
- `services.py`: Input validation (`validate_task_payload`) and summary statistics (`calculate_stats`).
- `templates/`: Jinja2 HTML templates (`base.html`, `index.html`).
- `static/`: Vanilla CSS (`styles.css`) and client-side JS (`app.js`).
- `tests/test_app.py`: `pytest` test suite using temporary SQLite databases.

## Coding Conventions
- Python 3.10+ with `from __future__ import annotations` and type hints on all functions.
- Keep database SQL in `db.py` and business/validation logic in `services.py`.
- Always return JSON error responses with `{"error": "<message>"}` and an appropriate 4xx HTTP status code.
- Never trust raw user input; strip whitespace and validate against `VALID_STATUSES` (`todo`, `in_progress`, `done`) and `VALID_PRIORITIES` (`low`, `medium`, `high`).
- Every bug fix or new feature must include a corresponding `pytest` test in `tests/test_app.py`.

## Commands
- Run the web server: `python app.py`
- Run the test suite: `pytest -v`
