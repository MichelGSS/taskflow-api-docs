# TaskFlow API specification vs. implementation audit

During live testing against `https://test-writechoice.onrender.com`, six differences surfaced between the original `openapi.yaml` contract and the running Express service. This engineering handoff documents each finding, how the public documentation handles it today, and recommended backend or contract alignments.

## Summary of findings

| ID | Area | Severity | Original `openapi.yaml` | Live server behavior | Public docs mitigation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **F-01** | `PATCH /tasks/{task_id}` empty payload | Medium | States *"At least one field must be provided"* and implies `400 Bad Request` when fields are missing | Returns `200 OK` for `{}` or unrecognized fields and updates `updated_at` | Recommends sending at least one field and documents live `{}` behavior in `<Note>` and FAQ |
| **F-02** | Malformed JSON syntax | Medium | Documents JSON `Error` schema (`{ error, message }`) for `400` responses | Express body-parser returns an HTML `400 Bad Request` page before reaching JSON error middleware | Adds `Content-Type` check before `response.json()` in `guides/handle-errors.mdx` |
| **F-03** | OpenAPI 3.1.0 nullable syntax | Low | Declares `openapi: 3.1.0` while using OpenAPI 3.0 `nullable: true` (omitted on `PATCH` `description`) | Returns `null` when `description` is omitted and clears `description` when `{"description": null}` is sent to `PATCH` | Upgraded `api-reference/openapi.yaml` to JSON Schema `type: ["string", "null"]` |
| **F-04** | Trailing slash in `servers[0].url` | Low | Uses `https://test-writechoice.onrender.com/` | Routes are mounted at `/projects` and `/tasks`; trailing slash causes `//projects` in naive URL joins | Stripped trailing slash in `api-reference/openapi.yaml` |
| **F-05** | Missing `Content-Type` header on writes | Low | Not called out in endpoint descriptions | Omitting `Content-Type: application/json` skips body parsing and returns `400` (`field is required`) even for valid JSON text | Documented in `guides/handle-errors.mdx` and `api-reference/errors.mdx` |
| **F-06** | Resource lookup gaps | Informational | Only defines five endpoints (`POST /projects`, `POST /tasks`, `GET /projects/{project_id}/tasks`, `PATCH /tasks/{task_id}`, `DELETE /tasks/{task_id}`) | `GET /projects` and `GET /tasks/{task_id}` return `404`; query parameters such as `?status=done` on task lists are ignored | Added `<Warning>` to persist `project_id` on creation and client-side filtering examples |

## Recommended engineering follow-ups

1. **Enforce non-empty `PATCH` updates (F-01):** Reject `PATCH /tasks/{task_id}` requests that contain none of `status`, `title`, or `description` with `400 Bad Request` (`{"error": "Bad Request", "message": "Provide at least one field to update: status, title, or description."}`).
2. **Catch JSON syntax errors in Express (F-02):** Add an Express error-handling middleware that intercepts `SyntaxError` instances with `status === 400` from `express.json()` and returns the standard JSON `Error` payload instead of HTML.
3. **Consider `GET /projects` and `?status=` filtering (F-06):** Adding project listing and optional status filtering on `GET /projects/{project_id}/tasks` reduces client state coupling as projects grow.
4. **Add `DELETE /projects/{project_id}` (F-06):** Without a project deletion endpoint, every Quickstart run and every `scripts/contract_smoke_test.py` run leaves an empty project on the server that nobody can remove. A delete endpoint (for example, one that returns `409 Conflict` while the project still contains tasks) lets integrations and automated tests clean up after themselves.
