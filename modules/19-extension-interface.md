# Module 19: Generic Extension Adapter Interface

> A documentation-level contract for optional MCP connectors, CLIs, local skills, and explicitly authorized browser workflows. It reserves a stable integration boundary; it does not claim that any candidate adapter is installed, compatible, or authorized.

## 1. Routing Rule

Probe capabilities at run time. Use an extension only when it is the clearest available route for the current task, then follow its own operating instructions. Keep the canonical v2 literature envelope, material/evidence gates, collaboration disclosure, and six permission gates unchanged.

An adapter may read or transform only the minimum inputs needed for its declared operation. It must not scan unrelated directories, upload a full manuscript by default, install dependencies, modify a connector, or start monitoring merely because its capability exists.

Candidate integrations and their intended routes are listed in `docs/roadmap/integration-candidates.md`. A roadmap entry has status `candidate/unprobed` until an actual run verifies otherwise.

## 2. Adapter Request

Use a request equivalent to the following envelope. It may be represented in memory or in a project-local run log; it is not a new global configuration file.

```json
{
  "schema_version": "1.0",
  "run_id": "review_...",
  "task_id": "task_...",
  "input_revision": 1,
  "base_draft_revision": 1,
  "base_draft_sha256": "...",
  "base_references_sha256": "...",
  "base_materials_manifest_sha256": "...",
  "adapter": {"id": "vendor-or-skill-name", "version": "verified-or-unknown"},
  "operation": "search|read|fetch|convert|polish|trace|other",
  "route": "mcp|cli|local_skill|browser_gui",
  "parameters": {},
  "inputs": [
    {
      "paper_id": "p_0001",
      "material_id": "m_0001",
      "path": "_pdfs/example.pdf",
      "sha256": "...",
      "source": "user-supplied"
    }
  ],
  "authorized_operations": []
}
```

Input files must be an explicit allowlist. Never include API keys, authorization codes, cookies, bearer tokens, or session credentials in this envelope. `authorized_operations` references specific consent records; it is not a self-asserted permission grant.

## 3. Adapter Result

Return a result equivalent to:

```json
{
  "schema_version": "1.0",
  "run_id": "review_...",
  "task_id": "task_...",
  "input_revision": 1,
  "output_revision": 1,
  "base_draft_revision": 1,
  "base_draft_sha256": "...",
  "base_references_sha256": "...",
  "base_materials_manifest_sha256": "...",
  "adapter": {"id": "vendor-or-skill-name", "version": "verified-or-unknown"},
  "route": "mcp|cli|local_skill|browser_gui",
  "status": "success|degraded|blocked|error",
  "started_at": "ISO-8601",
  "ended_at": "ISO-8601",
  "outputs": [{"path": "...", "sha256": "...", "read_back": true}],
  "source_records": [],
  "warnings": [],
  "degradations": [],
  "consent_records": []
}
```

Only report `success` after the actual output was produced and read back as appropriate. Empty, truncated, or partial results remain `degraded`, `blocked`, or `error`; never silently turn them into an empty corpus or a completed review.

Write new outputs to versioned paths. Preserve existing user work on failure. Late asynchronous results must match `run_id`, `task_id`, and `input_revision`. For manuscript-dependent work, the result must also carry `base_draft_revision` and `base_draft_sha256`; immediately before merging, reread and hash the current source and require exact equality with both fields. Bind and recheck `base_references_sha256` and `base_materials_manifest_sha256` when the operation depends on those records.

If a human or agent changed the manuscript or any bound dependency during execution, quarantine the result and adjudicate it against the new baseline. Never merge it directly, overwrite the newer draft, or treat matching `input_revision` alone as sufficient. The same stale-result rule applies to polishing, citation tracing, review comments, and other asynchronous adapters.

## 4. Permission Mapping

Reuse the six existing permissions and apply their union when an operation crosses categories:

| Operation | Required gate |
|---|---|
| Add, register, or modify an MCP/connector | `connector_changes` |
| Install an adapter, CLI, package, or runtime | `dependency_install` |
| Operate a real browser or authenticated website | `browser_control` |
| Write Zotero, ivySCI, or another persistent library | `library_write` |
| Upload a paper/PDF, publish a request or comment, or send private content to an external service | `external_submission` |
| Schedule polling, monitoring, or recurring citation tracing | `background_monitor` |

Read-only public search normally needs no additional gate, but its terms, rate limits, and source coverage still apply. An adapter result is a clue until normal identifier binding, full-text, and claim-support checks are complete.

## 5. Route-Specific Constraints

- **MCP:** inspect actual tools and authorization; do not alter connector configuration implicitly.
- **CLI:** verify existence and version, use bounded commands, capture exit status and actual output files.
- **Local skill:** load and follow the matching installed skill before domain operations; a named skill is not automatically available on another machine.
- **Browser GUI fallback:** use only after a CLI/API route is unavailable or unsuitable and the user authorizes browser control. Never bypass a paywall, CAPTCHA, access control, or institutional license restriction.

For document-template or polishing adapters, preserve canonical citation identifiers and the disclosure. Any scientific wording change invalidates prior independent verification and triggers the evidence audit again.

For citation-tracing adapters, record every edge's direction (`backward` or `forward`), source, retrieval time, and `paper_id` path. Report actual coverage only; never claim exhaustive ancestry or descendant coverage.

## 6. Provenance and Disclosure

Store adapter run records under `_logs/extension_runs/` when they affect a manuscript or evidence pool. Record the actual route, source identifiers, hashes, warnings, permission receipts, and read-back state. If the extension materially changes the paper or supplies an external service used by the work, synchronize the disclosure under `shared/collaboration-protocol.md`.

This interface deliberately does not implement automatic uploading, persistent-library writing, background monitoring, connector registration, or dependency installation.
