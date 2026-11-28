# Agent instructions for TaskFlow API documentation

Use this guide when editing, extending, or generating integration code from this repository.

## Project architecture

- **Platform:** Mintlify (`docs.json`) with OpenAPI 3.1.0 (`api-reference/openapi.yaml`).
- **Information architecture:** Diátaxis quadrants: Tutorials (`quickstart.mdx`), Explanation (`concepts/`), How-to guides (`guides/`), and Reference (`api-reference/`), plus Resources (`resources/`).
- **Editorial standard:** Google Developer Documentation Style Guide: active voice, present tense, second-person address (`you`), sentence-case headings without terminal punctuation, uppercase-underscore placeholders (`PROJECT_ID`, `TASK_ID`), and no em-dashes in prose. Keep infrastructure details (`Express`, `Render`) in `API_AUDIT_NOTES.md`, not in public MDX pages.

## TaskFlow API invariants

Keep generated examples and documentation aligned with verified live server behavior (`https://test-writechoice.onrender.com`):

1. **Authentication:** Every request requires `Authorization: Bearer <api_key>`. Auth middleware runs before route matching.
2. **Headers on writes:** All `POST` and `PATCH` requests require `Content-Type: application/json`.
3. **Strict five-endpoint surface:** Only `POST /projects`, `POST /tasks`, `GET /projects/{project_id}/tasks`, `PATCH /tasks/{task_id}`, and `DELETE /tasks/{task_id}` exist. Never invent `GET /projects`, `GET /tasks/{task_id}`, or `DELETE /projects/{project_id}`.
4. **Task lifecycle:** `POST /tasks` always sets `status` to `pending`. Valid `PATCH` statuses are `pending`, `in_progress`, and `done` (bidirectional). Send `{"description": null}` to clear a description.
5. **Resilience:** Configure at least a 65-second client timeout across all languages (`--max-time 65`, `AbortSignal.timeout(65_000)`, `timeout=65`), and verify `Content-Type` includes `application/json` before parsing error bodies (malformed JSON returns an HTML `400` page).

## Verification checklist

Run all checks from the repository root after editing any file:

```bash
mint validate
mint broken-links --check-anchors
vale --minAlertLevel=warning index.mdx quickstart.mdx concepts guides resources api-reference README.md SUBMISSION_SUMMARY.md API_AUDIT_NOTES.md AGENTS.md
python scripts/contract_smoke_test.py
```
