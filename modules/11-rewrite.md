# Module 11: Draft-Based Rewriting

> Rewrites specific sections of an existing draft while preserving the author's voice, finalized content, tracked-change decisions, and the canonical v2 citation/evidence contract.

## Agent Instructions

You are performing targeted rewriting of an existing draft. **Minimal change, precise replacement** — only modify what the user requests. Never accept/reject human tracked changes or overwrite a newer human/agent draft implicitly.

### Core Principle

| Draft Region | Treatment |
|-------------|-----------|
| User-finalized sections (no annotation) | **Keep verbatim** — do not change a single character |
| User-specified rewrite sections | Rewrite while matching style and context |
| Placeholders (..., [TODO], [待补充]) | Fill only with verified substantive content |
| Underdeveloped sections | Expand while preserving original intent and approved scope |

### Pre-flight Check

- [ ] User has provided a draft file (PDF, DOCX, or Markdown) and specified which sections to rewrite
- [ ] Pipeline config and `shared/collaboration-protocol.md` loaded
- [ ] Original source, hash, tracked-change state, and expected `draft_revision` recorded
- [ ] References normalized into the canonical v2 `papers` envelope and Module 05 identity checks completed
- [ ] Existing numeric/author-date citations mapped unambiguously to `{REF:paper_id}` in a new source version; unknown mappings remain blockers
- [ ] `_workspace/materials_manifest.json` and claim-evidence mapping established; critical main texts/supplements explicitly requested
- [ ] Default AI disclosure initialized and actual pre-run history marked as observed, author-reported, or unknown

If these steps cannot be completed, continue only with explicit pending decisions and a visibly labeled evidence-limited route. Do not claim normal citation/material/independent verification.

### Workflow

#### Step 1: Extract Draft Content Without Changing Revision State

**PDF**: `pdftotext -layout draft.pdf draft.txt`, then inspect rendered pages where layout matters.

**DOCX**: Use the existing Word document capability to read text, comments, and tracked changes without accepting or rejecting them. If pandoc is already available and appropriate, use a preserving mode such as `--track-changes=all`; never default to `--track-changes=accept` or `reject`. Accepting/rejecting revisions is a separate explicit user decision.

**Markdown**: Read directly and compute the current hash before editing.

#### Step 2: Identify Rewrite Regions

Priority order:
1. **User's explicit instructions** (highest priority): "rewrite section 3", "expand the methodology"
2. **Visual annotations/comments**: interpret only with their tracked-change/comment state preserved
3. **Text markers**: "……", "[TODO]", "[待补充]", "[TBD]", empty sections
4. **Structural gaps**: sections significantly shorter than peers, subject to the approved outline

#### Step 3: Normalize the Reference System

Build `{reference_content} → {paper_id}` from the canonical v2 pool, not from reference-list order alone.

1. Resolve every existing citation to a stable `paper_id`; bind candidate DOI/PMID/other identifiers under the normal identity protocol.
2. Replace existing numeric/author-date citations with `{REF:paper_id}` only in a new versioned source manuscript. Ambiguous mappings remain visible blockers.
3. New references enter the canonical pool and complete identity, material, and claim-support verification before use.
4. Numeric citation order is a rendering output. Do not preserve old numbers at the expense of canonical IDs, and do not append unverified references merely to avoid renumbering.

#### Step 4: Rewrite

For each requested section:

1. Read surrounding context and match the author's formality, terminology, and level of detail.
2. Use only claims supported by the evidence record and its original-source locator; wiki summaries are indexes only.
3. Write `{REF:paper_id}` placeholders and retain unknown-citation/full-text blockers.
4. Keep non-target sections unchanged and do not strengthen causal or quantitative wording during style matching.
5. Record actual agent changes and synchronize the AI disclosure/collaboration log.

#### Step 5: Generate a Guarded, Versioned Document

Before writing, reread and hash the current source. If it differs from the expected baseline, stop and review the differences instead of overwriting it.

Write to a new path such as:

```text
_workspace/11_rewrite_r{draft_revision}_{short_source_hash}.md
```

Produce:
- Original content preserved outside the requested regions;
- Rewritten content with canonical `{REF:paper_id}` citations;
- An updated canonical reference pool, not manually appended unverified numbering;
- A change summary and new source hash;
- A synchronized AI disclosure and collaboration event.

### Output Template

```markdown
# Rewrite Summary

## Baseline
- Source path and SHA-256
- Input/draft revision and tracked-change state

## Sections Modified
- Section X: {description of changes}

## Sections Preserved
- Section A, B, C: unchanged

## Reference and Evidence Changes
- {paper_id mappings, verification states, and unresolved blockers}

## Content
{full document with changes integrated and synchronized AI disclosure}
```

### Quality Gates

- [ ] Only specified sections were modified; no human revision was auto-accepted/rejected
- [ ] Baseline hash was rechecked and output used a new versioned path
- [ ] All citations use canonical `paper_id` placeholders; unknown mappings block normal delivery
- [ ] Critical claims pass the materials and grade-A evidence gates
- [ ] Writing style matches original without adding unsupported claims
- [ ] AI disclosure and collaboration log reflect the actual rewrite
- [ ] Change summary and new hash are complete
- [ ] Citation/material/anti-hallucination audits and fresh independent verification are rerun before normal delivery
