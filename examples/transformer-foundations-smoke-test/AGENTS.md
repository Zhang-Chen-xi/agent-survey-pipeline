# Public Transformer Smoke-Test Example

## Scope

This is a sanitized, three-open-access-paper validation example, not a comprehensive or systematic review. Public arXiv metadata and final deliverables are included; original PDFs and full-text dumps are regenerated online rather than redistributed.

## Local Use

1. Read `kimi/ENTRY.md` in the repository root.
2. Use `review_config.example.json` and `review_progress.example.json` only as templates for a new project.
3. Keep this example unchanged. Copy templates to a separate research directory and assign a new `run_id`.
4. Run `python scripts/verify_windows_setup.py` for offline checks or `python scripts/verify_windows_setup.py --online` for the full public-paper check.

## Evidence and Permissions

All six permission gates default to `false`. Any dependency installation or other gated action requires a separate, operation-specific user approval. The one-time Playwright installation recorded in `run_record.json` is historical evidence, not permission for future installs.

Use `{REF:paper_id}` in source drafts. Unknown IDs fail rendering. Do not claim A-grade evidence without downloaded full text and a verbatim, located quote.
