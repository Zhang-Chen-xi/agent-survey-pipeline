# Research Project Agent Instructions

> Copy this file to a new research project as `AGENTS.md`, then replace only the project fields. Read existing project instructions before merging; do not overwrite user content.

## Project

- Topic: `<USER-CONFIRMED TOPIC>`
- Scope: `<USER-CONFIRMED SCOPE>`
- Prompt repository: `<ABSOLUTE PATH TO agent-survey-pipeline>`
- Project root: `<ABSOLUTE LOCAL PROJECT PATH OUTSIDE CLOUD-SYNCED DIRECTORIES>`

## Required Startup

1. Read `<prompt repository>\kimi\ENTRY.md` and the shared protocols it names.
2. Read this project's `review_config.json` and `_workspace\review_progress.json` if present.
3. Confirm the project root is writable and not in a cloud-synchronized directory.
4. Probe current capabilities; do not treat previous capability results as current.
5. Use `review_config.json` and `_workspace\review_progress.json` as the only configuration and checkpoint files.

## Data and Evidence

- Canonical literature data: `_workspace\02_references.json`, schema v2.0 with `papers` and stable `paper_id`.
- Draft citations: `{REF:paper_id}` only; unknown IDs fail delivery.
- Evidence: `_evidence\`; quotes must be verbatim and checkable against retrieved text.
- References: `_references\`; PDFs: `_pdfs\`; deliverables: `_delivery\`; logs: `_logs\`.
- Temporary scripts and disposable caches belong in the system temporary directory, not this project.

## Permissions

All six permission gates remain `false` unless the user explicitly approves a specific operation. Never infer consent from silence or inactivity. Do not modify global skills, memory, connectors, schedules, browser state, dependencies, persistent libraries, or external services without the matching approval.

## Delivery

Use built-in Word heading styles and an automatic table of contents. Use SimSun for Chinese body text and Times New Roman for English text. Verify actual DOCX/PDF output before reporting completion. Preserve incomplete or failed outputs and record degradation rather than fabricating success.
