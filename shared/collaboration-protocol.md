# Human–AI Collaboration and Disclosure Protocol

> Cross-cutting protocol for recording what humans and AI agents actually did, keeping the manuscript disclosure synchronized, and preserving revision provenance. It does not replace venue-specific authorship or AI-use policies.

## 1. Canonical Records

Use the existing run and revision identifiers and keep these project-local records:

```text
{output_dir}/_logs/collaboration_log.jsonl
{output_dir}/_workspace/ai_use_disclosure.md
{output_dir}/_workspace/review_progress.json
```

The JSONL log is append-only during a run. Each event should record `run_id`, `task_id`, `input_revision`, `draft_revision`, actor (`human`, `main_agent`, or `subagent`), actual tool or harness when known, scope, input and output paths, hashes when useful, verification performed, and timestamp. Record actions, not private prompts, credentials, full source texts, or speculative attribution.

Revision identifiers have different meanings:

- `input_revision`: revision of user inputs and run scope; existing pipeline rules continue to govern it.
- `draft_revision`: revision of the source manuscript after a human or agent edit.
- `output_revision`: revision of a rendered DOCX, PDF, or other artifact.

Disclosure progress uses `ai_disclosure_status` values `not_started`, `local_initialized`, `in_draft`, `synchronized`, and `user_reminded`. Bind `ai_disclosure_draft_revision` and, after the reminder, `ai_disclosure_user_reminded_at`. A new substantive edit moves a previously reminded disclosure back to `synchronized` until the user is reminded about the new state. Initialization is idempotent: read and merge existing records rather than resetting them to `not_started`.

A platform version number is not a substitute for any of these identifiers. Bind their correspondence explicitly in the progress or review record.

## 2. Synchronize After Every Substantive Change

After each drafting, rewriting, polishing, review-response, or human-edit batch:

1. Read the current source before editing and preserve human changes.
2. Make only the authorized edit; do not silently overwrite another actor's work.
3. Record what actually changed, who or what changed it, and which checks were really run.
4. Update `_workspace/ai_use_disclosure.md` and the corresponding manuscript disclosure.
5. Update `review_progress.json` with the new draft or output revision and any pending decisions.

When an out-of-band human edit is detected, inspect the difference and ask for missing contribution information when needed. Never infer authorship from prose style, and never replace the human version with an older agent copy.

## 3. Disclosure Is a Default Draft Section

Unless the target venue requires another placement, include an unnumbered `AI Use and Human–AI Collaboration Disclosure` after the References and before writing notes or appendices. The section is part of the draft by default, not something invented only at final delivery.

Explicitly remind the user:

- when the first draft contains the disclosure;
- whenever a substantive newly disclosed use is added; and
- before final delivery, so the user can check institutional or venue rules.

Early drafts may contain clearly marked placeholders such as `[PENDING: confirm actual human verification]`. Unknown history stays `unknown` or `author-reported`; it must not be filled with plausible-sounding claims. If the user explicitly chooses a separate disclosure file or a venue-required omission, record that decision and keep the project-local disclosure synchronized.

Use this structure, adapting it to actual work rather than copying it unchanged:

```markdown
## AI Use and Human–AI Collaboration Disclosure

During [date or revision range], [actual tools, providers, and harness; versions only when verified]
assisted with [actual tasks and manuscript scope]. The human author performed [actual human
contributions and decisions]. The checks actually completed were [real checks and their scope].

Internal subagent review, if used, was an internal quality-control step and not external peer review.
External services used were [none / service, operation, manuscript version, and data sent]. Any public
preprint submission, external AI review, or later public version is identified explicitly. Reviewer
comments were treated as advisory and were not used as scientific evidence.

The human author reviewed [only what was actually reviewed] and remains responsible for the final
content, citations, interpretation, and submission. Historical AI use before this run was
[author-reported details / unknown].
```

Do not claim that a human checked every citation, that an independent verifier passed a revision, or that a public upload excluded administrative metadata unless those checks actually occurred. AI authorship or bylines follow the target platform's rules and a separate explicit human decision; they are not automatic consequences of using this protocol.

## 4. Lightweight Logs or Local Git for Large Projects

For a large, multi-session, or heavily revised survey, explicitly suggest one or both of:

- simple human and agent event logs using the JSONL fields above; or
- project-local Git version control for source manuscripts and text evidence manifests.

Do not run `git init`, commit, change Git configuration, or initialize a repository without the user's approval. Keep private PDFs, credentials, cookies, licensed supplements, and personal data out of Git unless the user has explicitly chosen an appropriate private repository. Git and logs aid provenance; neither is an immutable legal audit trail.

## 5. Final Synchronization Gate

Before formal delivery:

- [ ] The disclosure exists in the required location and matches the final `draft_revision`.
- [ ] The user has been explicitly reminded to review it.
- [ ] Every named tool, review route, upload, and verification statement is supported by actual records.
- [ ] Human edits after the last agent revision have been merged and reflected in the disclosure.
- [ ] The final artifact read-back confirms that the disclosure was not dropped during rendering.
- [ ] Hash and revision bindings are stored outside the manuscript; do not insert a self-referential full-file hash into the file being hashed.
