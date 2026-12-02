# DevTrack — Gemini CLI Course App

A lightweight **Flask + SQLite** task and study tracker built for teaching **Gemini CLI** (`gemini-cli`) concepts:
- Project memory (`GEMINI.md`)
- `@file` context references
- Shell execution (`!pytest`)
- Debugging & test-driven fixes
- End-to-end feature development
- Custom slash commands (`.gemini/commands/*.toml`)

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Visit `http://127.0.0.1:5000` and follow `COURSE_GUIDE.md`.

## Running Tests

```bash
pytest -v
```

> Note: On a fresh clone, 3 core tests pass and 3 Lab 3 tests intentionally fail as debugging exercises for students.
