# Evidence & Permission Protocol

> Cross-cutting protocol (v2.0) referenced by `citation-protocol.md`, Modules 05, 09, and both orchestrator entry points (`survey-agent.md`, `paper-agent.md`). Defines how full-text evidence is graded, how identifiers are bound to papers, how external actions are gated, and how failures must be reported.

## Protocol Version: 2.0

This document is the single source of truth for the **evidence layer** of the pipeline. Citation *identity* verification is governed by `citation-protocol.md`; this protocol governs what may be asserted *about* a paper and what the agent is allowed to *do*.

## 1. Three-State Separation

Three independent states must never be conflated:

| State | Question it answers | Established by |
|-------|--------------------|--------------------|
| Identity verification | Is this a real paper with correct metadata? | 6-step cascade (`citation-protocol.md`) |
| Full-text availability | Do we actually possess the full text locally? | Download manifest + file existence + non-empty extraction |
| Claim support | Does the source actually support this specific statement? | Evidence grading below (A/B/C) |

A `VERIFIED` paper whose full text was never retrieved does **not** support an A-grade claim. A PDF file that exists on disk but yields no extractable text is **not** available full text.

## 2. Evidence Grades for Claims

Every load-bearing claim in a draft must be traceable to one of:

| Grade | Requirement | Strength |
|-------|-------------|----------|
| **A** | Quoted verbatim from retrieved full text, with a locator (page / section / paragraph) | Strong — may state the claim as supported |
| **B** | Taken from the official publisher/indexer abstract only | Medium — claim must be weakened to what the abstract literally says |
| **C** | Cross-citation: a verified paper mentions the target, but we have not read either the full text or the official abstract | Weak — label as reported-by-source; never present as confirmed fact |

Hard rules:

1. **Critical claims require grade A.** A claim flagged `critical: true` (central result, quantitative conclusion, priority/novelty assertion) may not rest on B or C evidence — retrieve the full text or omit/rephrase the claim.
2. **B-grade evidence must carry an `Abstract` locator**, so the reader can see the claim never left the abstract.
3. Quotes must be verbatim and must actually appear in the retrieved text file (grep-checkable). A paraphrase is not a quote.
4. Evidence files must live inside the designated evidence directory; never reference paths outside it.

## 3. Identifier Binding Verification

API metadata is not trustworthy on its own. Before accepting DOI / PMID / PMCID / arXiv-ID from any search or enrichment endpoint, confirm the identifier belongs to **the paper being described**, not to a paper it references.

Known trap (observed in the wild): a PubMed parsing path that walks all `ArticleId` elements of a record can overwrite the correct title's DOI/PMC with identifiers of articles listed in its reference list. Rule: every identifier that will be written into the unified record must be independently confirmed (resolve the DOI and compare titles, or cross-check PMID against the publisher page). Unconfirmed identifiers are kept as `pending` clues, never as verified fields.

## 4. Permission Gates

Six named permissions control all external or destructive side effects. They live in `{output_dir}/review_config.json` as booleans and default to **false**. The only checkpoint file is `{output_dir}/_workspace/review_progress.json`; legacy `pipeline_config.json` and `pipeline_state.json` names must not be introduced into new runs:

```json
{
  "external_submission": false,
  "background_monitor": false,
  "connector_changes": false,
  "browser_control": false,
  "dependency_install": false,
  "library_write": false
}
```

Rules:

1. **Silence is not consent.** A user not objecting does not grant a permission; only an explicit affirmative does.
2. **No idle-timeout auto-proceed.** Waiting for an answer never turns into "assume yes and act".
3. Granting one action is not a standing grant. Publication/submission to any external service additionally requires a **public-disclosure warning**: once pushed, content may be cached or indexed and cannot be fully retracted.
4. Before any gated action, re-state which permission is being used and for what exact operation.

## 5. Conservative Failure Policy

Failures must degrade toward "unknown", never toward a fabricated success or a false accusation:

- Network error, timeout, or no-match in verification → status `error` or `unverified`, **never** evidence that the paper is fabricated.
- HTTP 200 on a landing page is not identity verification; metadata must still match.
- Never delete or drop a candidate reference because of a low citation count; citation count is popularity, not validity.
- Partial results are preserved on failure — do not delete or overwrite existing outputs when a run fails; write to a new versioned path instead.
- Length-limited API responses (e.g., truncated full text) must be recorded in `degradation_log`, not silently treated as complete.

## 6. Unified Literature Record (v2 schema)

All modules exchange literature through one envelope:

```json
{
  "schema_version": "2.0",
  "papers": [
    {
      "paper_id": "p_0001",
      "title": "...", "authors": [], "year": 2024, "venue": "...",
      "type": "journal", "bibkey": null,
      "doi": null, "pmid": null, "pmcid": null, "arxiv_id": null,
      "abstract": "...",
      "url": "...", "source": "...",
      "verification_status": "pending",
      "sources": [],
      "fulltext_status": "none",
      "fulltext_path": null,
      "tags": [], "notes": ""
    }
  ],
  "search_queries_used": [],
  "degradation_log": []
}
```

`paper_id` is the stable internal key: assigned once, never recycled, and referenced by citations, evidence records, and wiki pages. `bibkey` is a derived rendering key, never a replacement for `paper_id`. `pmid` and `pmcid` are distinct namespaces and must never be substituted for one another. Legacy `references` / `ref_id` input must be migrated explicitly with `scripts/migrate_references.py`; readers must reject unknown shapes rather than silently producing an empty corpus.

## 7. Citation Placeholders

Drafts cite with `{REF:paper_id}` placeholders, not hand-written numbers. Final numbering is compiled at the source-markdown level immediately before DOCX/PDF rendering; any placeholder whose `paper_id` is unknown to the pool **must fail the build**, not be dropped silently.

## 8. Scope Honesty

This protocol grounds PRISMA-S-style reporting discipline (documented searches, provenance, degradation logs) but does **not** claim to be a full systematic-review engine. If the user asks for a systematic review, meta-analysis, or protocol registration, say what this pipeline does and does not cover before starting.

## 9. Key-Materials Gate

At initialization, explicitly ask the user for known seed papers, primary studies behind central claims, and the supplements needed to interpret methods, additional experiments, tables, or numerical results. User-supplied materials are an acquisition route, not automatically verified evidence: copy them into the non-synchronized project without changing the originals, then bind identity/version, compute hashes, and test extraction or read the rendered pages.

Track materials in `{output_dir}/_workspace/materials_manifest.json` with `run_id`, `input_revision`, and a `materials` array. Each material should include a stable `material_id`, optional `paper_id`, kind (`main_pdf`, `supplement`, `data`, or `other`), project-local path, SHA-256, provenance, version identity, full-text status, and the claim identifiers it supports.

Rules:

1. A missing critical main text blocks the A-grade claims that depend on it. Use `[FULL TEXT REQUIRED:paper_id]` and request the PDF or another readable full text.
2. A main PDF does not establish support for claims located only in a supplement. The relevant supplement must be retrieved and read or those claims remain blocked.
3. If the user chooses to wait, replace a source, narrow scope, or continue with an abstract-level draft, record that decision. A waiver is not `verified` and cannot raise an evidence grade.
4. New materials, changed hashes, new claims, or replacement references invalidate the affected earlier audit. Re-run identity, material, citation, and claim-support checks before delivery.
5. A formally delivered draft with unresolved critical gaps must be visibly labeled evidence-limited; do not call it verified or publication-ready.

## 10. Review Sources and One-Shot External Authorizations

AI reviews and human reviewer comments are revision inputs, not evidence grades. Internal subagent review remains internal even when independent instances are used. External AI review, including AiraXiv, may identify questions but cannot itself support a factual, numerical, novelty, or safety claim. Record an `accept/reject/defer` decision and independently verify every accepted scientific change.

The six booleans in `review_config.json` are standing defaults, not a substitute for operation-specific consent. A one-shot authorization is a single authorized external transaction recorded in `review_progress.json` with service, operation, target, exact artifact hash, revision, warning acknowledged, timestamp, and completion state. It expires after that transaction or when the artifact, target, or operation changes. Keep the standing permission `false` unless the user intentionally requests a broader setting; silence never changes either record.

For manuscript/PDF uploads, consent precedes the first upload-session creation or other content transmission, not merely the final publish call. See `modules/18-airaxiv-review.md` for the optional public-preprint route.
