# Gemini CLI Course Guide (Instructor & Student Labs)

Welcome to **DevTrack**, a Python/Flask sandbox built specifically to teach the core concepts of **Gemini CLI** (`gemini`).

---

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000` in your browser, then open a second terminal in this folder and launch `gemini`.

---

## Lab 1: Codebase Exploration & `@` File References
**Concept:** Navigating an unfamiliar codebase without manually reading every file.

Try these prompts in `gemini`:
1. `Explain the architecture of this project and how a request to POST /api/tasks flows from the browser to SQLite.`
2. `Compare @app.py and @services.py — where does validation happen?`
3. `List all API endpoints in @app.py and their status codes.`

---

## Lab 2: Project Memory with `GEMINI.md`
**Concept:** How `GEMINI.md` automatically gives Gemini CLI persistent project context and coding rules.

1. Run `/memory show` inside Gemini CLI to see what `GEMINI.md` loaded.
2. Ask Gemini CLI: `What coding conventions must I follow when adding a new endpoint here?`
3. **Exercise:** Add a rule to `GEMINI.md` (e.g., *"All new API endpoints must include a brief docstring and return a `timestamp` field"*), then ask Gemini CLI to draft a new `/api/version` endpoint and observe how it follows your new rule.

---

## Lab 3: Debugging with Gemini CLI & Shell Mode (`!`)
**Concept:** Combining AI reasoning with real command execution (`!pytest`).

Run the test suite from inside Gemini CLI:
```text
!pytest -v
```
You will see **3 passing tests** and **3 failing tests** (`test_bug1_*`, `test_bug2_*`, `test_bug3_*`).

1. **Bug 1 (Combined Filter):** Ask Gemini CLI:
   `Why does test_bug1_filter_by_status_and_search_query fail? Inspect @db.py and fix it.`
2. **Bug 2 (Validation):** Ask Gemini CLI:
   `Inspect @services.py and fix validate_task_payload so test_bug2_reject_whitespace_title_and_invalid_status passes.`
3. **Bug 3 (Empty DB Stats):** Ask Gemini CLI:
   `What happens if all tasks are deleted and /api/stats is called? Check @services.py and fix Bug 3.`

Re-run `!pytest -v` until all 6 tests pass!

---

## Lab 4: Writing New Tests
**Concept:** Using Gemini CLI to expand test coverage.

Prompt:
> `Look at @tests/test_app.py and @app.py. Add pytest tests for: (1) updating a non-existent task returns 404, and (2) deleting a non-existent task returns 404.`

---

## Lab 5: Implementing a New Feature (End-to-End)
**Concept:** Planning and implementing changes across backend, frontend, and tests.

Prompt:
> `Add a GET /api/export endpoint in @app.py that returns all tasks as a downloadable JSON or CSV file, and add an "Export" link in @templates/base.html. Write a pytest test for it.`

---

## Lab 6: Custom Slash Commands (`.gemini/commands/`)
**Concept:** Creating reusable team workflows with `.toml` command files.

1. Inspect `.gemini/commands/review.toml` and `.gemini/commands/lesson-hint.toml`.
2. Run `/review` inside Gemini CLI to have it audit your Lab 3–5 changes against `GEMINI.md`.
3. **Exercise:** Create `.gemini/commands/explain-route.toml` that accepts `{{args}}` (a route path) and explains its handler, DB calls, and templates.
