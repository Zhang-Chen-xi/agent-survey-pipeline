# Module 18: Optional AiraXiv External AI Review

> Uses an AiraXiv public preprint submission as an optional source of external AI revision comments. This is not required for delivery, is not private peer review, and must never be inferred from a general request to review a manuscript.

## 1. Scope and Review Source

Label this route `airaxiv_ai` and preserve the distinction:

- Subagent adversarial review is `internal_subagent_adversarial`, even when performed by separate agents or models.
- AiraXiv review is external to the local agent team, but remains AI-generated feedback rather than human peer review or experimental validation.
- Neither source is scientific evidence. Neither can supply an A/B/C evidence grade, a new factual claim, a numerical result, or a citation by itself.

Skipping this module never blocks the internal review and local delivery route.

## 2. Initialization and Read-Only Probe

Initialize this capability only when the user opts into external review:

1. Check that the AiraXiv MCP connector is already configured and its tools are available. Adding or changing the connector requires `connector_changes` consent.
2. Authentication uses the user's AiraXiv API key through the connector's Authorization configuration. Never write the key, signed upload URL, or bearer token into prompts, JSON, Markdown, Git, logs, or long-term memory.
3. Run a read-only account/capability probe such as `get_api_key_info`. A `401` means the user needs to regenerate or reconfigure the key; do not bypass it.
4. Query and report current account usage and platform limits before every new submission and every version update. Historical limits or another session's quota are not current availability. If quota or authentication status is unavailable, stop before upload.
5. Record the capability result in `review_config.json.capabilities` or a run log without secrets. Do not turn this probe into an upload smoke test.

Read-only public operations (`get_paper_info`, `get_paper_content`, `get_paper_reviews`, `get_paper_comments`, or PDF URL retrieval) do not authorize any write operation.

## 3. Mandatory Informed Consent Before Bytes Leave the Machine

Every new submission and every new-version update is a separate `external_submission` operation. Obtain consent before `create_upload`, a public `pdf_url` submission, or any other step that sends manuscript content or metadata to the service.

The confirmation must identify:

- AiraXiv as the service and `submit` or `update` as the action;
- the target `paper_id` for an update, or explicitly state that this is a new public preprint;
- the exact sanitized PDF, its SHA-256, local `draft_revision`, and `input_revision`;
- the intended metadata and author list, including any proposed AI author entry; and
- current quota information and the disclosure warning below.

> This operation sends the specified manuscript PDF and metadata to AiraXiv. Even if the submission first enters moderation, it may subsequently become public and may be cached, indexed, or copied by third parties. Deletion, withdrawal, or a later version does not guarantee removal of earlier versions or copies.

Treat the submission as potentially public from the moment it is sent. Permission for one version does not cover another hash, another target record, a retry after an uncertain upload result, a public comment, or a later update. Record the operation-specific authorization in `review_progress.json`; do not convert it into a standing boolean permission. Reset any temporary gate after the transaction.

One authorized immutable-PDF transaction may include its required technical steps:

```text
create_upload → HTTP PUT of the original PDF bytes → complete_upload
→ submit_paper (new paper) OR update_paper (specified existing paper)
```

Do not repeat a failed or uncertain PUT/submission in a tight loop. Reconcile state and obtain fresh authorization if another external attempt is needed.

## 4. Build a Separate Public-Release Copy

Never overwrite the course, institutional, or private source document. Create a versioned public-release PDF and inspect its visible pages and metadata.

Remove or exclude the following administrative content unconditionally. Any residual administrative item is a hard block before `create_upload` or other content transmission:

- course names/codes, assignment instructions, class schedules, grades, deadlines, and teaching locations;
- student IDs, instructor or teaching-assistant names, and administrative acknowledgements;
- school covers, similarity-check pages, private comments, tracked changes, hidden text, and appendices not meant for release; and
- administrative information in filenames, PDF properties, headers, and footers.

Human author name, affiliation, and AI byline are publication choices to confirm explicitly, not fields to strip or add automatically. Record the pre-upload audit and final hash. The uploaded bytes must be the same bytes that were authorized and inspected.

## 5. Submit, Read the Review, and Preserve Provenance

After submission, report only the returned state, including `submission_id`, `paper_id`, moderation status, and version information actually returned. Do not claim approval or review completion while the state is pending.

Do not create a background monitor or poll repeatedly by default. A user-requested status check is a bounded manual read; recurring monitoring requires `background_monitor` consent. If reviews are not yet available, record `pending` or `unverified` and continue local work only when appropriate.

Once available, save the returned review verbatim or as a faithful structured record under `_workspace/reviews/`, binding at least:

```text
run_id, task_id, input_revision, reviewed draft SHA-256,
AiraXiv paper_id, platform version, submission_id, review identifier,
retrieval timestamp, source=airaxiv_ai
```

If the current draft differs from the reviewed hash, mark the review `stale` and relocate every comment before acting. If the platform does not expose enough version information, set `alignment: unverified`; do not claim the review addresses the latest version.

### Public Read-Back for Every New Submission and Update

This gate applies to the first submission and every later version, not only to iterative updates. When the submitted version becomes publicly accessible, perform a bounded read-back of public metadata, author list, platform version, and public PDF. Compare the downloaded public PDF SHA-256 with the authorized local public-release copy and record the result.

If the paper is still in moderation, not public, or the PDF/metadata cannot be retrieved, record `pending` or `unverified` and state exactly what was not checked. Do not start default polling and do not claim public alignment. Any accessible mismatch blocks a claim of successful version alignment and is reported to the user for a new decision.

## 6. Evidence-Adjudicated Revision

Create an adjudication record for every substantive comment:

| Field | Required content |
|---|---|
| Comment | Exact concern and manuscript location |
| Decision | `accept`, `reject`, or `defer` |
| Rationale | Scope, reasoning, and decision owner |
| Evidence | Full-text/data locator supporting any scientific change, or `not verified` |
| Revision | New `draft_revision` and actual edited location |
| Audit | Citation, material, and anti-hallucination recheck result |

Do not accept comments by score, reviewer confidence, majority vote, or plausibility. Reject or defer scope-expanding suggestions when their sources are absent from the verified corpus or when the user has frozen the scientific text. A rejected suggestion may remain a documented future direction; it must not be silently replaced with invented evidence.

After edits, run the material, citation, and anti-hallucination gates again and obtain independent verification under Module 14. External review is a source of questions and revision suggestions, never a substitute for those gates.

## 7. Optional Multi-Version Iteration

A further cycle is optional:

```text
revise locally → independent verification → user scientific/content approval
→ new informed consent for the exact new PDF → update_paper
→ retrieve version-matched review → adjudicate again
```

Stop when the user freezes the work, remaining comments are unsupported or out of scope, quota is unavailable, or additional cycles no longer produce evidence-backed improvements. Do not upload merely to seek a higher score.

When a public update is authorized, align both scientific content and AI disclosure. Apply the same public read-back and hash-comparison gate used for the first submission; a mismatch or inaccessible verification is reported honestly rather than claimed as aligned.

Public comments are a separate external publication action and are never bundled implicitly with paper submission or update consent.

## 8. Output Records

Store project-local evidence without credentials:

```text
_logs/airaxiv_<operation>_consent.json
_logs/airaxiv_<operation>_pre_upload_audit.json
_workspace/reviews/airaxiv_external_review.md
_workspace/reviews/airaxiv_adjudication.md
_workspace/review_progress.json
```

The general deployment verifier must remain offline. A successful offline deployment check is not evidence that the AiraXiv upload route was tested or succeeded.
