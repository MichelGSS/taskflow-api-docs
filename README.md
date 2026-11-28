<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./images/hero-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./images/hero-light.svg" />
    <img alt="TaskFlow REST API v1.0.0 documentation banner" src="./images/hero-light.svg" width="100%" />
  </picture>
</p>

# TaskFlow API documentation

[![Live Docs](https://img.shields.io/badge/Live%20Docs-michel--fixing--it.mintlify.site-4F46E5)](https://michel-fixing-it.mintlify.site)
[![Docs QA](https://github.com/MichelGSS/taskflow-api-docs/actions/workflows/docs-qa.yml/badge.svg)](https://github.com/MichelGSS/taskflow-api-docs/actions/workflows/docs-qa.yml)
![Spec: OpenAPI 3.1.0](https://img.shields.io/badge/OpenAPI-3.1.0-3730A3)
![Style: Google Dev Docs](https://img.shields.io/badge/Style-Google%20Dev%20Docs-166534)
![Contrast: WCAG 2.2 AA](https://img.shields.io/badge/Contrast-WCAG%202.2%20AA-0F766E)

Public developer documentation for the **TaskFlow API** (`https://test-writechoice.onrender.com`), built with **Mintlify**, organized around the **Diátaxis** framework, and linted against the **Google Developer Documentation Style Guide**.

**Live portal:** [https://michel-fixing-it.mintlify.site](https://michel-fixing-it.mintlify.site) ([`llms.txt`](https://michel-fixing-it.mintlify.site/llms.txt))

**Key documents in this repository:** [Submission summary](./SUBMISSION_SUMMARY.md) · [API audit notes](./API_AUDIT_NOTES.md) · [OpenAPI 3.1.0 spec](./api-reference/openapi.yaml) · [Postman collection](./collections/taskflow-api.postman_collection.json) · [Agent guide](./AGENTS.md)

## Highlights

- **Verified against the live API:** Every endpoint, payload, error message, and edge case was tested against `https://test-writechoice.onrender.com`. Six discrepancies between the original specification and the live server are documented for engineering in [`API_AUDIT_NOTES.md`](./API_AUDIT_NOTES.md).
- **Strict OpenAPI 3.1.0 and interactive playground:** Fixed `nullable` syntax to JSON Schema `type: ["string", "null"]`, stripped trailing slashes from `servers[0].url`, added named `400` response examples, and curated `cURL`, `JavaScript`, and `Python` `x-codeSamples` with unified 65-second timeouts.
- **Accessible visuals:** Custom brand colors, SVG banners, custom light and dark vector diagrams, and the theme-switcher button are checked against WCAG 2.2 AA color contrast guidelines, with accessible ARIA labels on SVGs.
- **Ready for humans and AI tools:** Includes four custom vector diagrams (light and dark), a ready-to-import Postman v2.1 collection with auto-chained `project_id` and `task_id` variables, Mintlify `markdown.instructions` for `.md` exports, and [`AGENTS.md`](./AGENTS.md).
- **Automated Docs-as-Code QA:** Enforced locally and in GitHub Actions with `mint validate`, `mint broken-links --check-anchors`, Vale (`Google` package, 0 warnings), and a live Python contract smoke test.

## Documentation architecture

The portal separates content into the four Diátaxis quadrants plus supporting resources:

| Section | Location | Purpose |
| :--- | :--- | :--- |
| **Overview** | [`index.mdx`](./index.mdx) | Base URL, cold-start note, five-endpoint workflow diagram, and endpoint map |
| **Tutorial** | [`quickstart.mdx`](./quickstart.mdx) | Five-step onboarding covering `POST`, `GET`, `PATCH`, and `DELETE` in three languages |
| **Explanation** | [`concepts/architecture.mdx`](./concepts/architecture.mdx) | Resource hierarchy, sequence flow, bidirectional task status lifecycle, and API boundaries |
| **How-to guides** | [`guides/`](./guides) | Practical recipes for authentication, client-side filtering, nullable descriptions, and error handling |
| **API reference** | [`api-reference/`](./api-reference) | OpenAPI 3.1.0 specification, error catalog, and interactive endpoint pages |
| **Resources** | [`resources/`](./resources) | Frequently asked questions and `v1.0.0` release changelog |

## Local development

Prerequisites: Node.js 18 or later and Python 3.10 or later (for the live smoke test).

```bash
npm install -g mint
mint dev
```

Open `http://localhost:3000` to preview the portal and test endpoints live with the **Try it** playground.

## Quality assurance

Run the complete validation suite from the repository root:

```bash
# Validate docs.json, MDX pages, and OpenAPI 3.1.0 specification
mint validate

# Verify internal links and heading anchors
mint broken-links --check-anchors

# Lint prose against the Google Developer Documentation Style Guide
vale sync
vale --minAlertLevel=warning index.mdx quickstart.mdx concepts guides resources api-reference README.md SUBMISSION_SUMMARY.md API_AUDIT_NOTES.md AGENTS.md

# Run the live API contract smoke test (9 checks)
python scripts/contract_smoke_test.py
```

The smoke test deletes the task it creates, but each run leaves one empty project named `[smoke-test] <UTC timestamp>` on the server because TaskFlow has no `DELETE /projects/{project_id}` endpoint. See F-06 in [`API_AUDIT_NOTES.md`](./API_AUDIT_NOTES.md).

## Repository layout

```text
.
├── docs.json                     # Mintlify config, tabs, and AI instructions
├── style.css                     # Theme switcher and table layout
├── index.mdx                     # Landing page and workflow diagram
├── quickstart.mdx                # Five-minute end-to-end tutorial
├── concepts/
│   └── architecture.mdx          # Data model, sequence, and state diagrams
├── guides/
│   ├── authentication.mdx        # Bearer auth setup and 401 troubleshooting
│   ├── manage-task-lifecycle.mdx # Project IDs, filtering, PATCH, and DELETE
│   └── handle-errors.mdx         # Safe JSON parsing and 65s cold starts
├── resources/
│   ├── faq.mdx                   # Integration FAQ and AI/MCP usage
│   └── changelog.mdx             # v1.0.0 release notes
├── api-reference/
│   ├── openapi.yaml              # OpenAPI 3.1.0 spec with x-codeSamples
│   ├── introduction.mdx          # Base URL, auth, formats, and Try it guide
│   ├── errors.mdx                # HTTP 400, 401, and 404 catalog
│   ├── projects/
│   │   └── create-project.mdx    # POST /projects
│   └── tasks/                    # Create, list, update, and delete task pages
├── collections/
│   └── taskflow-api.postman_collection.json
├── scripts/
│   └── contract_smoke_test.py    # Live API contract smoke test (9 checks)
├── images/                       # Light and dark SVG hero and diagrams
├── logo/                         # Light and dark SVG brand wordmarks
├── favicon.svg                   # Custom SVG favicon
├── .vale.ini                     # Vale config (Google Dev Docs style)
├── styles/                       # Google Vale rules and TaskFlow vocab
├── .github/workflows/docs-qa.yml # CI for Mintlify, links, and Vale
├── API_AUDIT_NOTES.md            # Engineering handoff (6 live findings)
├── SUBMISSION_SUMMARY.md         # Written summary for WriteChoice review
└── AGENTS.md                     # API invariants for AI coding agents
```
