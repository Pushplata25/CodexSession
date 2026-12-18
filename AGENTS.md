# Repository guidance

## Purpose and layout

CodexLab is a small task-tracking API and a training exercise for using Codex.
Read `README.md` for the lab workflow and requested exercise requirements.
The stack is Python 3.11+, FastAPI, Pydantic v2, and Uvicorn. There is no
separate frontend or database server.

- `app/main.py`: HTTP routes, query parameters, response models, and 404 handling.
- `app/schemas.py`: Pydantic models, validation, status and priority enums.
- `app/service.py`: task creation, retrieval, filtering, and completion logic.
- `app/store.py`: JSON storage and numeric ID generation.
- `data/tasks.json`: tracked sample data; also modified by runtime writes.
- `requirements.txt`: dependency version ranges.

The application has five explicit endpoints: `GET /health`, `GET /tasks`,
`GET /tasks/{task_id}`, `POST /tasks`, and `POST /tasks/{task_id}/complete`.
FastAPI also provides documentation at `/docs` and the schema at `/openapi.json`.

## Local development

Run commands from the repository directory (`CodexLab`, one level below the
current workspace root). Use the existing `.venv` when available. On Windows
PowerShell, calling its interpreter directly avoids activation requirements:

```powershell
# Initial setup only, if the virtual environment does not exist:
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Start the development server:
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

# Smoke checks in another shell:
Invoke-RestMethod http://127.0.0.1:8000/health
Invoke-RestMethod http://127.0.0.1:8000/tasks
.\.venv\Scripts\python.exe -m pip check
```

On macOS/Linux, use `.venv/bin/python` instead. Confirm that the system Python
is a working interpreter before creating an environment. Check for an existing
server on port 8000 before starting another instance.

## Implementation conventions

Keep HTTP concerns in `main.py`, validation in `schemas.py`, business rules in
`service.py`, and file operations in `store.py`. Follow the existing four-space
indentation, snake_case functions, type hints, and short docstrings. Keep changes
focused on the requested task and avoid unnecessary dependencies.

New tasks start as `open`, default to medium priority, receive the next numeric
ID, and use UTC timestamps. Completion is intended to set status to `done` and
record `completed_at`. Missing individual tasks return HTTP 404.

## Training behavior and verification

The starter intentionally contained a broken status comparison, completion that
did not persist, and an accepted but unused `q` search parameter. These exercises
are now implemented; consult the current code when discussing lab behavior.

Run the standard-library regression suite with
`.\.venv\Scripts\python.exe -m unittest discover -s tests -v`
(use `.venv/bin/python` on macOS/Linux). Tests use temporary storage or mocked
reads to preserve sample data. There is no configured linter. Also verify relevant
behavior with focused API requests or isolated checks. For filtering/search
changes, cover omitted parameters, each filter alone, combined filters, and
case-insensitive title/description matching. For persistence changes, verify a
subsequent read, rather than relying only on the mutation response.

Inspect Git status before editing. API calls can modify `data/tasks.json`;
prefer temporary data for automated checks and preserve pre-existing data edits.
Before committing, distinguish test-generated changes from user changes and
exclude or restore only changes known to come from your own checks. Do not
commit `.venv`, caches, or `.env`. Summarize the diff and verification results.
