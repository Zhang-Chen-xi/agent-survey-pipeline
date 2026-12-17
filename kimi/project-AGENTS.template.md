# Research Project Agent Instructions

> Copy this file to a new research project as `AGENTS.md`, then replace only the project fields. Read existing project instructions before merging; do not overwrite user content.

## Project

- Topic: `<USER-CONFIRMED TOPIC>`
- Scope: `<USER-CONFIRMED SCOPE>`
- Prompt repository: `<ABSOLUTE PATH TO agent-survey-pipeline>`
- Project root: `<ABSOLUTE LOCAL PROJECT PATH OUTSIDE CLOUD-SYNCED DIRECTORIES>`

## Required Startup

1. Read `<prompt repository>\kimi\ENTRY.md` and the shared protocols it names, including `shared/collaboration-protocol.md`.
2. Read this project's `review_config.json` and `_workspace\review_progress.json` if present.
3. Confirm the project root is writable and not in a cloud-synchronized directory.
4. Probe current capabilities; do not treat previous capability results as current.
5. Explicitly request known key-paper PDFs and claim-relevant supplements; initialize `_workspace\materials_manifest.json`.
6. Use `review_config.json` and `_workspace\review_progress.json` as the only configuration and checkpoint files.

## Data and Evidence

- Canonical literature data: `_workspace\02_references.json`, schema v2.0 with `papers` and stable `paper_id`.
- Draft citations: `{REF:paper_id}` only; unknown IDs fail delivery.
- Materials: `_workspace\materials_manifest.json`; critical claims require the relevant readable main text and any claim-relevant supplements.
- Evidence: `_evidence\`; quotes must be verbatim and checkable against retrieved text.
- Collaboration: `_workspace\ai_use_disclosure.md` and `_logs\collaboration_log.jsonl`; the manuscript disclosure is included by default and synchronized after actual human/agent edits.
- Reviews: `_workspace\reviews\`; internal adversarial rounds and fresh independent verification bind the exact draft hash and revision.
- References: `_references\`; PDFs: `_pdfs\`; deliverables: `_delivery\`; logs: `_logs\`.
- Temporary scripts and disposable caches belong in the system temporary directory, not this project.

## Permissions

All six permission gates remain `false` unless the user explicitly approves a specific operation. Never infer consent from silence or inactivity. Do not modify global skills, memory, connectors, schedules, browser state, dependencies, persistent libraries, or external services without the matching approval.

## Delivery

Use built-in Word heading styles and an automatic table of contents. Use SimSun for Chinese body text and Times New Roman for English text. Verify actual DOCX/PDF output before reporting completion. Preserve incomplete or failed outputs and record degradation rather than fabricating success.

Before delivery, enforce the key-materials gate and rerun citation and anti-hallucination checks. Normal delivery requires fresh independent verification status `pass` on the final source/output revisions: `fail` returns to repair; `degraded/unavailable` blocks normal delivery and permits only an explicit user-approved, visibly labeled evidence-limited route with unresolved items preserved. Read back the final AI disclosure. The disclosure is included in drafts by default and must be explicitly brought to the user's attention. Any optional AiraXiv submission/update/comment follows Module 18 and requires its own informed public-release consent; candidate adapters follow Module 19 and are not assumed to be installed.
