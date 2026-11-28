#!/usr/bin/env python3
"""Live API contract smoke test for the TaskFlow API.

Verifies the five-endpoint lifecycle and documented edge cases (auth middleware,
required Content-Type header, HTML 400 on malformed JSON, whitespace trimming,
empty PATCH payloads, nullable descriptions, and client-side filtering) against
the live server. Requires Python 3.10+.

Note: Each run cleans up its created task, but leaves behind one test project
because TaskFlow does not expose a DELETE /projects endpoint.
"""

import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone

BASE_URL = os.environ.get("TASKFLOW_BASE_URL", "https://test-writechoice.onrender.com").rstrip("/")
API_KEY = os.environ.get("TASKFLOW_API_KEY", "tf-live-4a8f2c1e9b3d7e6a")
HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}


def request(
    method: str,
    path: str,
    body: dict | None = None,
    headers: dict | None = None,
    raw_body: bytes | None = None,
) -> tuple[int, str, dict | str]:
    """Send an HTTP request and parse JSON only when Content-Type advertises JSON."""
    url = f"{BASE_URL}{path}"
    data = raw_body if raw_body is not None else (json.dumps(body).encode("utf-8") if body is not None else None)
    req = urllib.request.Request(url, data=data, headers=headers or HEADERS, method=method)

    def decode(resp_headers, payload_bytes: bytes) -> tuple[str, dict | str]:
        content_type = resp_headers.get("Content-Type", "")
        text = payload_bytes.decode("utf-8", errors="replace")
        if "application/json" in content_type.lower():
            return content_type, json.loads(text)
        return content_type, text

    try:
        # Use a 70s timeout so the first call survives an idle cold start
        with urllib.request.urlopen(req, timeout=70) as resp:
            ct, parsed = decode(resp.headers, resp.read())
            return resp.status, ct, parsed
    except urllib.error.HTTPError as exc:
        ct, parsed = decode(exc.headers, exc.read())
        return exc.code, ct, parsed


def main() -> int:
    print(f"Verifying TaskFlow API contract at {BASE_URL}...")

    # 1. Auth middleware runs before route matching
    status, _, err = request("GET", "/projects/abc/tasks", headers={"Content-Type": "application/json"})
    assert status == 401 and isinstance(err, dict) and err.get("error") == "Unauthorized", f"Expected 401: {status} {err}"
    print("PASS: 401 Unauthorized before route matching")

    # 2. Malformed JSON returns an HTML 400 response instead of JSON
    status, ct, html_err = request("POST", "/projects", raw_body=b"{invalid json")
    assert status == 400 and "text/html" in ct.lower() and isinstance(html_err, str), f"Expected HTML 400: {status} {ct}"
    print("PASS: Malformed JSON returns HTML 400 (safely handled via Content-Type check)")

    # 3. Missing Content-Type skips JSON body parsing and returns JSON 400
    status, _, no_ct = request(
        "POST",
        "/projects",
        raw_body=json.dumps({"name": "No Content-Type"}).encode("utf-8"),
        headers={"Authorization": f"Bearer {API_KEY}"},
    )
    assert status == 400 and isinstance(no_ct, dict) and no_ct.get("error") == "Bad Request", f"Expected 400: {no_ct}"
    print("PASS: Missing Content-Type returns 400 Bad Request")

    # 4. POST /projects trims whitespace and returns 201 Created
    # The prefix and timestamp make leftover test projects easy to identify later
    project_name = f"[smoke-test] {datetime.now(timezone.utc):%Y-%m-%dT%H:%MZ}"
    status, _, project = request(
        "POST",
        "/projects",
        {"name": f"  {project_name}  ", "description": "  Automated contract check  "},
    )
    assert status == 201 and isinstance(project, dict) and project["name"] == project_name, f"Unexpected project: {project}"
    project_id = project["project_id"]
    print(f"PASS: POST /projects (trimmed) -> {project_id}")

    # 5. Fresh project returns total=0 and empty tasks list
    status, _, empty_list = request("GET", f"/projects/{project_id}/tasks")
    assert status == 200 and empty_list["total"] == 0 and empty_list["tasks"] == [], f"Unexpected empty list: {empty_list}"
    print("PASS: GET /projects/{project_id}/tasks (empty)")

    # 6. POST /tasks ignores provided status and always initializes to "pending"
    status, _, task = request(
        "POST",
        "/tasks",
        {"project_id": project_id, "title": "Verify docs", "description": "Run live checks", "status": "done"},
    )
    assert status == 201 and task["status"] == "pending", f"Expected pending task: {task}"
    task_id = task["task_id"]
    print(f"PASS: POST /tasks -> {task_id} (forced status=pending)")

    # 7. GET /projects/{project_id}/tasks ignores query filtering
    status, _, task_list = request("GET", f"/projects/{project_id}/tasks?status=done")
    assert status == 200 and task_list["total"] == 1 and len(task_list["tasks"]) == 1, f"Unexpected list: {task_list}"
    print("PASS: GET /projects/{project_id}/tasks (populated, ignores ?status=done)")

    # 8. PATCH /tasks/{task_id}: empty {} -> 200, null description clears field, valid & invalid status
    status, _, noop = request("PATCH", f"/tasks/{task_id}", {})
    assert status == 200 and noop["status"] == "pending", f"Expected 200 on empty PATCH: {noop}"
    status, _, cleared = request("PATCH", f"/tasks/{task_id}", {"status": "in_progress", "description": None})
    assert status == 200 and cleared["status"] == "in_progress" and cleared["description"] is None, f"Unexpected PATCH: {cleared}"
    status, _, invalid = request("PATCH", f"/tasks/{task_id}", {"status": "completed"})
    assert status == 400 and isinstance(invalid, dict) and invalid.get("error") == "Bad Request", f"Expected 400: {invalid}"
    print("PASS: PATCH /tasks/{task_id} (empty {}, description=null, status transition, and 400)")

    # 9. DELETE /tasks/{task_id} succeeds once and returns 404 on repeat
    status, _, deleted = request("DELETE", f"/tasks/{task_id}")
    assert status == 200 and "successfully deleted" in deleted.get("message", ""), f"Expected 200 delete: {deleted}"
    status, _, not_found = request("DELETE", f"/tasks/{task_id}")
    assert status == 404 and not_found.get("error") == "Not Found", f"Expected 404 on repeat delete: {not_found}"
    print("PASS: DELETE /tasks/{task_id} (delete & 404 confirmation)")

    print("All live TaskFlow API contract checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
