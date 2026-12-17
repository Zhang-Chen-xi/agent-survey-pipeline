# Kimi Work Local Entry

> Local adapter for the `local/kimi-work` branch. This file is project-local; it does not register a global skill or modify agent memory. For a new Windows + Kimi Work deployment, read `docs/deployment/windows-kimi-work.md` and run `scripts/verify_windows_setup.py` before starting a research project.

## 1. Read Order

For every research run:

1. Read the research project's `AGENTS.md` and `review_config.json` in full.
2. Read `shared/evidence-protocol.md`, `shared/citation-protocol.md`, and `shared/anti-hallucination.md`.
3. Read `kimi/tool-map.md` and probe current capabilities; do not rely on a previous run's capability list.
4. For a literature survey, read `survey-agent.md`. For other academic papers, read `paper-agent.md`.
5. Read `modules/00-init.md`, then only the modules required by the selected mode.

## 2. Canonical Run Files

Use these names and no parallel legacy variants:

```text
{output_dir}/review_config.json
{output_dir}/_workspace/review_progress.json
{output_dir}/_workspace/02_references.json
{output_dir}/_references/references.bib
{output_dir}/_pdfs/
{output_dir}/_evidence/
{output_dir}/_delivery/
{output_dir}/_logs/
```

`review_progress.json` must carry `run_id`, `input_revision`, current and completed phases, pending user decisions, and checkpoints. Pending decisions remain pending until the user explicitly resolves them.

The v2 literature envelope is the source of truth. Use `papers` and stable `paper_id`; use `{REF:paper_id}` in outlines and source manuscripts. `bibkey`, numeric citations, and LaTeX citations are rendering outputs only. Unknown citation IDs must fail the build.

For legacy `references` / `ref_id` data, make a new migrated file rather than overwriting the source:

```bash
python scripts/migrate_references.py --input <legacy.json> --output <references-v2.json>
```

Unknown JSON shapes must fail closed. Never interpret them as an empty corpus.

Render citations only after the source and reference pool are ready. The renderer refuses unknown IDs and does not create partial output:

```bash
python scripts/render_citations.py --references <references-v2.json> --input <draft.md> --output <rendered.md> --format numeric
```

Use `--format latex` for `\cite{bibkey}` output. Existing outputs are preserved unless `--force` is explicitly supplied.

## 3. Permission and Safety Contract

All six permissions in `review_config.json` start as `false`. Before a gated action, state the exact operation and obtain the matching explicit consent. Silence, inactivity, and permission for a different action do not count.

Do not:

- register global skills, change connectors, modify memory, or create schedules without separate approval;
- install packages or change system proxy settings by default;
- control a browser or automate an authenticated site without `browser_control` consent;
- write a persistent knowledge base without `library_write` consent;
- submit, publish, email, or push content without `external_submission` consent and a disclosure warning.

Keep prompts and code in the prompt repository, research evidence and deliverables in the research project, and disposable caches in the system temporary directory. Do not place run data in cloud-synchronized directories.

## 4. Execution Routes

- **Survey:** follow `survey-agent.md`; verification is a blocking gate and the outline requires user approval.
- **Paper:** follow `paper-agent.md`; select full, design, analysis, rewrite, polish, or submission mode explicitly.
- **Legacy migration:** normalize first, inspect counts and identifier mappings, then run the selected route.
- **Helper scripts:** use the local Python scripts only for their validated scope. Agent-native retrieval may replace them, but it must preserve the same schema and evidence states.

## 5. Evidence and Failure Rules

Identity verification, full-text availability, and claim support are independent. A metadata-verified paper without retrieved full text cannot support an A-grade claim. B-grade claims need an `Abstract` locator; C-grade claims must be labeled as reported-by-source.

Network errors, timeouts, no-match, and incomplete indexing produce `error` or `unverified`, not proof of fabrication. Preserve partial outputs and write recovered runs to new versioned paths. Accept late results only when `run_id`, task, and `input_revision` all match.

## 6. Delivery Gate

Before DOCX or PDF delivery:

1. Resolve every `{REF:paper_id}` against the canonical pool; fail on unknown IDs.
2. Check that every critical claim has grade-A evidence with a verbatim quote and locator.
3. Re-run the citation and anti-hallucination audit after the final revision.
4. Use built-in heading styles and an automatic table of contents for Word documents; apply SimSun to Chinese body text and Times New Roman to English text.
5. Inspect the actual output. Do not claim visual verification, page count, or citation resolution without checking the generated file.
