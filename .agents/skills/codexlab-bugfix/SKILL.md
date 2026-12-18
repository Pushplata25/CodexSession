---
name: codexlab-bugfix
description: Reproduce and fix reported bugs in the CodexLab FastAPI task API using a failing regression test, a focused code fix, and test and API verification. Use for bug-fixing requests in this repository.
---

# CodexLab bug fixes

Take a reported bug through reproduction, a failing regression test, a code fix,
and passing verification. Fix the application so the test passes; do not weaken
the expected behavior just to make a failing test green.

## Establish the failure

- Find the repository directory containing `app/main.py` and `requirements.txt`;
  it may be the `CodexLab` subdirectory of the workspace. Read its `AGENTS.md`.
- Inspect Git status, including staged changes, before editing. Preserve existing
  application changes, task data, and the staging state. Leave new edits unstaged
  and uncommitted unless the user asks otherwise.
- Establish expected behavior from the request and current API contract. Trace
  routes in `app/main.py`, validation in `app/schemas.py`, business rules in
  `app/service.py`, and persistence in `app/store.py` as relevant.
- Reproduce the reported behavior and record actual versus expected results.
  The original lab bugs may already be fixed. If the report cannot be reproduced,
  check the input and running code, report what passed, and request a missing
  example when needed. Do not reintroduce a bug to demonstrate a failure.

## Write the regression test before fixing code

Use standard-library `unittest` under `tests/test_*.py`, following the existing
tests. Test the observable behavior, not a particular implementation. Run the
new or extended test against the current implementation and confirm it fails
for the reported reason. Resolve import, fixture, or environment failures before
treating the failure as evidence of the application bug.

For read-only business rules, patch `app.service.load_tasks` with representative
records. For persistence, use `tempfile.TemporaryDirectory` and patch
`app.store.DATA_FILE` to a temporary JSON file; restore the patch with cleanup.
Verify a subsequent read from disk, not just the mutation response. Never point
mutation tests at the user's `data/tasks.json` or rely on a whole-file restore
that could overwrite concurrent user edits.

Choose cases relevant to the report. For filtering, distinguish title matches
from description matches and check mixed case, no matches, omitted filters, and
combined status/search where applicable. For completion, check saved status,
completion timestamp, unchanged unrelated records, and missing-task behavior.

## Fix and verify

Make the smallest application change that satisfies the intended behavior. Keep
HTTP concerns in routes, validation in schemas, business rules in the service,
and storage operations in the store. Do not expand the task to unrelated lab
exercises or introduce a new test framework for this workflow.

From the repository root, use the existing virtual environment:

```powershell
# Example targeted run; select the test file covering the reported bug.
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_completion.py -v

# After the focused test passes, run the complete suite.
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
git diff --check
```

On macOS/Linux, use `.venv/bin/python`. Confirm process exit codes; a later
successful shell command must not hide a failing test run.

For HTTP-specific behavior, also verify the real endpoint, response status, and
payload. Use an isolated server with temporary storage for requests that write
data. Read-only checks can use the development server. Confirm that the server
is serving the edited code; automatic reload has previously stalled on Windows.
Restart only the identified development server when needed, and clean up any
temporary verification server you started.

Finish by inspecting the diff and task-data status. Report the reproduction,
root cause, files changed, test commands and results, and any remaining blocker.
Distinguish automated regression tests from manual HTTP checks, and state
explicitly if reproduction or verification could not be completed.
