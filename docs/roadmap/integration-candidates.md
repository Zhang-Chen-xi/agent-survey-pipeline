# Optional Integration Candidates

> These are recorded ideas, not installed capabilities or delivery promises. Every item starts as `candidate/unprobed`; use `modules/19-extension-interface.md` for common request, result, permission, provenance, and degradation rules.

## Candidate Register

| Candidate | Intended use | Preferred route and fallback | Gates and acceptance boundary |
|---|---|---|---|
| ivySCI（研飞）MCP | Literature search, project/library reading, notes and selected paper resources | Probe the actual MCP tools first | Connector changes need `connector_changes`; persistent library writes need `library_write`. Returned metadata still requires identity and evidence checks. |
| Zotero or another literature manager | Existing collections, attachment discovery, metadata export and optional library updates | Official local/remote API or CLI when available | Reading a selected collection is different from writing it. Writes need `library_write`; never scan or upload an entire library by default. |
| 科研通文献互助／PDF acquisition | Obtain otherwise unavailable papers through lawful user-requested channels | Verify a CLI first **if one actually exists**; otherwise ask permission for real-browser GUI control | Browser fallback needs `browser_control`; posting a request or uploading material needs `external_submission`. Never bypass paywalls, CAPTCHA, or access controls. A downloaded file still needs identity and readability checks. |
| `paper-to-word-template` | Prescribed Word template migration, native fields, cross-references, field caches and final DOCX verification | Load the installed local skill only when the task matches | Preserve the actual template package and user source. Verify actual fields and rendered output; do not claim an original template was preserved if it had to be reconstructed from a PDF. |
| `research-paper-refiner` | Academic English diagnosis and polishing | Load the installed local skill when available | Protect meaning, citations, evidence grades and the AI disclosure. New numbers or stronger claims are forbidden without evidence; substantive edits invalidate old verification. |
| `claude-scientific-skills` | Possible future domain-specific scientific workflows | Evaluate source, license, code scope, permissions and each skill separately before any allowlist entry | Naming a third-party collection does not imply trust, installation, compatibility, or authorization. Install or connector changes require their own gates. |
| Human–AI paper reading companion | Reading maps, terminology support, questions, annotations and human decisions | Local manuscript/full-text tools plus the collaboration protocol | Assistance does not replace full-text reading. Record which passages were actually read and which interpretations remain human decisions. |
| Seed-paper citation-path tracing | Backward/forward literature expansion and provenance of discovery routes | Scholarly metadata APIs, MCP or a bibliography adapter | Record each edge, direction, source, timestamp and `paper_id` path. Recurring tracing needs `background_monitor`; report only measured coverage, never exhaustive completeness. |

## Promotion Checklist

Before moving any candidate from `candidate/unprobed` to a documented available route:

1. Confirm the exact tool, source, version and operating scope on the current machine.
2. Read its current skill or official documentation and identify every external/destructive action.
3. Obtain operation-specific permissions; do not use this roadmap as consent.
4. Run a minimal read-only test where possible, without private manuscript content.
5. Test the actual intended operation on a small, explicitly allowed input set.
6. Record adapter result, hashes, errors, source coverage and read-back verification.
7. Update `review_config.json.capabilities`, the run disclosure when relevant, and the deployment documentation with measured limits.

Do not add a permanent global connector, background monitor, or persistent library writer merely to complete this checklist.
