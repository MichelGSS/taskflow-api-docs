# TaskFlow API submission summary

## Process

1. **Tested the live API first:** Before writing a single page, I sent requests to all five endpoints and probed edge cases (missing headers, malformed JSON, empty `PATCH` payloads, whitespace trimming, query parameters, and missing routes) against `https://test-writechoice.onrender.com`. Documenting actual server behavior up front prevented the docs from repeating assumptions in the original spec.
2. **Cleaned up the OpenAPI 3.1.0 spec:** I updated `openapi.yaml` to valid OpenAPI 3.1.0 (`type: ["string", "null"]` instead of OpenAPI 3.0 `nullable: true`), removed the trailing slash from `servers[0].url` so generated paths don't contain `//`, added `required` fields on response schemas, added named `400` examples for endpoints with multiple validation errors, and wrote curated `cURL`, `JavaScript`, and `Python` `x-codeSamples`.
3. **Structured the Mintlify portal around the reader's workflow:** Because TaskFlow's five endpoints depend on one another (`POST /projects` → `POST /tasks` → `GET` / `PATCH` / `DELETE`), I split the site into two tabs (**Documentation** and **API reference**) so first-time readers get a five-step Quickstart and visual data model before diving into isolated endpoint specs.
4. **Verified every claim automatically:** I linted all Markdown and MDX files with Vale using the Google Developer Documentation Style Guide, ran `mint validate` and `mint broken-links --check-anchors`, tested the Quickstart and contract checks against the live server (`scripts/contract_smoke_test.py`), and tested the live **Try it** playground in a browser.
5. **How I used AI:** I used AI coding tools to speed up OpenAPI schema cleanup, multi-language code examples, Vale configuration, and automated checks, while personally verifying live server responses, editing out repetition and broken snippets, and making the structural and editorial decisions.

## Decisions on structure and content

- **Google Developer Documentation Style Guide:** I chose Google's guide over general consumer style guides because TaskFlow is a developer-facing REST API. Its conventions for placeholders (`PROJECT_ID`, `TASK_ID`), HTTP methods, and error descriptions fit API documentation naturally.
- **Four focused content layers plus troubleshooting:** I separated the Quickstart tutorial, conceptual architecture (with custom light and dark SVG entity, sequence, and state diagrams), task-oriented guides (authentication, lifecycle patterns, error handling), and the OpenAPI reference, and added a dedicated Error reference and FAQ so common pitfalls are easy to find.
- **Documenting spec vs. server differences transparently:** Testing uncovered six gaps between the original `openapi.yaml` and the live server, summarized in `API_AUDIT_NOTES.md`:
  - `PATCH /tasks/{task_id}` accepts `{}` with `200 OK` (updating `updated_at`) instead of returning `400`.
  - Malformed JSON returns an HTML `400` page rather than the JSON `Error` schema, so client examples check `Content-Type` before parsing JSON.
  - Omitting `Content-Type: application/json` causes body parsing to fail with `400`.
  - `GET /projects`, `GET /tasks/{task_id}`, and `DELETE /projects/{project_id}` don't exist, so the docs highlight persisting `project_id` on creation.
  - `GET /projects/{project_id}/tasks` ignores query parameters, so the lifecycle guide shows client-side filtering.
  - Idle cold starts can take up to 60 seconds, so all examples use a 65-second timeout (`--max-time 65`, `AbortSignal.timeout(65_000)`, `timeout=65`).
- **Practical extras for reviewers and developers:** I included a ready-to-import Postman v2.1 collection (`collections/taskflow-api.postman_collection.json`) that chains `project_id` and `task_id` automatically, plus `markdown.instructions` in `docs.json` so AI coding tools reading `.md` pages receive the core API constraints immediately.

## Challenges and what I would do differently with more time

- **Reconciling spec drift without confusing readers:** Explaining that `PATCH /tasks/{task_id}` should include at least one field while being honest that the live server accepts `{}` required careful phrasing and keeping internal stack details (`Express`, `Render`) out of public docs and inside `API_AUDIT_NOTES.md`.
- **With more time:** I would work with backend engineering to return JSON `400` errors on malformed JSON, add `GET /projects` and `?status=` query filtering, and set up a scheduled CI check that detects live API contract drift automatically.
