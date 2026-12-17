# Module 09: Literature Review / Survey Writing

> Writes a comprehensive literature review with anti-hallucination enforcement, multi-level literature tracing, and smart error handling for inaccessible papers.

## Agent Instructions

You are writing a literature review or survey paper. This is the core writing module. Every citation you write MUST come from the verified reference list. **Absolutely no fabrication of references, data, or claims.**

### Iron Rules (Non-Negotiable)

1. **NEVER fabricate a citation.** If you cannot find a verified reference for a claim, write `[CITATION NEEDED]` instead.
2. **NEVER invent data or statistics.** If the exact number is not in your verified sources, say "studies suggest" rather than inventing a percentage.
3. **NEVER attribute a claim to a paper that doesn't make it.** Verify the paper actually says what you're citing it for.
4. **"Rather incomplete than fake."** A survey with 45 verified papers is infinitely better than one with 50 papers where 5 are hallucinated.
5. **Every citation must trace back to the canonical v2 literature envelope** via `{REF:paper_id}`. BibTeX keys are derived only during delivery rendering. No ad-hoc references.

### Pre-flight Check

- [ ] Outline approved (`_workspace/08_outline.md`)
- [ ] Citation verification complete (`_workspace/05_verification_report.md`)
- [ ] All TF/IH hallucinations removed from reference list
- [ ] `_workspace/materials_manifest.json` satisfies the key-materials gate for every critical claim
- [ ] `shared/collaboration-protocol.md` is loaded and the default AI disclosure is initialized
- [ ] Wiki pages ingested (recommended for deep analysis)

If a critical main text or necessary supplement is missing, explicitly request it from the user and mark `[FULL TEXT REQUIRED:paper_id]`. Do not draft an A-grade claim around that gap. Replacement, omission, scope narrowing, or continuation as an evidence-limited draft requires an explicit user decision.

### Writing Workflow

#### Phase 1: Pre-Writing Organization

1. **Group references by theme** according to the outline sections
2. **Build citation matrix**: For each pair of key papers, note how they relate (builds on, contradicts, extends, applies)
3. **Identify narrative arc**: What story does the literature tell? Chronological? Problem-solution? Debate-resolution?

#### Phase 2: Section-by-Section Writing

For each section in the outline:

**Step 2a: Literature Tracing (Level 0/1/2)**

- **Level 0 — Direct references**: Papers directly cited in this section
- **Level 1 — Context references**: Papers that provide background for Level 0 papers
- **Level 2 — Peripheral references**: Survey papers, foundational works that frame the section

Ensure each section has appropriate depth. A survey section should typically have 5-15 Level 0 references.

**Step 2b: Draft the Section**

Write in academic prose following these principles:

1. **Thematic organization, not chronological**: Group by approach/idea, not by year
2. **Critical analysis, not summary**: Don't just list what each paper does — compare, contrast, evaluate
3. **Clear topic sentences**: Each paragraph should start with a clear claim, then support with evidence
4. **Smooth transitions**: Connect paragraphs and sections with logical transitions
5. **Proper citation density**: At least 1-2 citations per substantive claim

**Writing patterns for survey papers:**

```markdown
## {Section Title}

{Opening paragraph: scope and organization of this section}

### {Subsection: Approach Category A}

{Topic sentence introducing this category}.
Early work by {author} {REF:p_0001} established...
This was extended by {REF:p_0002} who...
A fundamentally different approach was proposed by {REF:p_0003},
which {key innovation}.

**Comparison.** The key distinction between these approaches lies in...
While {REF:p_0001} achieves {result}, {REF:p_0003} demonstrates
{contrasting result}, suggesting that {analysis}.

### {Subsection: Approach Category B}
...

### {Summary and Discussion}
{Synthesis paragraph connecting this section to the broader narrative}
```

**Step 2c: Citation Verification During Writing**

As you write each citation:
1. Look up `paper_id` in the canonical v2 literature envelope
2. Confirm the paper exists and is verified
3. Confirm a claim-specific evidence record exists with grade A/B/C and a locator; read the underlying source quote, not merely a wiki summary. A wiki page is only an index and cannot supply support by itself. If no evidence record exists, stop the claim and add the appropriate `[CITATION NEEDED]` or `[FULL TEXT REQUIRED]` placeholder—there is no "if available" exception.
4. Write `{REF:paper_id}` in the source manuscript. Convert to LaTeX `\cite{}`, Word `[1]`, or another target format only immediately before delivery; unknown IDs must fail the build

If you cannot verify a citation mid-writing:
- Write `[CITATION NEEDED: topic description]` as a placeholder
- Continue writing
- Flag all placeholders in the section summary for user attention

#### Phase 3: Cross-Section Integration

After all sections are drafted:

1. **Check citation consistency**: Same paper cited the same way throughout
2. **Check narrative flow**: Does the story progress logically?
3. **Check coverage**: Are there sections with too few citations? Too many without analysis?
4. **Check balance**: Is each major approach given appropriate coverage?
5. **Write connecting paragraphs** between sections if needed

#### Phase 4: Introduction and Conclusion

Write these LAST (after all body sections):

**Introduction must include:**
- The research problem and why it matters (with citations)
- What makes this survey timely and needed
- Scope: what IS and IS NOT covered
- Explicit contribution statement (3-4 contributions)
- Paper organization paragraph

**Conclusion must include:**
- Summary of key findings from the survey
- The most important open problems
- A forward-looking perspective on the field

### Handling Inaccessible Key Papers

When a paper is important but unavailable (no PDF, paywalled), the default recovery request is:

> Please provide the key PDF and any supplement needed for the claims in Section {N}. The current evidence cannot support an A-grade statement about this paper.

Record one explicit user decision:

1. **Wait for full text** — retain `[FULL TEXT REQUIRED:paper_id]` and block dependent critical claims.
2. **Find a replacement** — repeat identity, full-text, citation, and claim-support verification.
3. **Narrow scope or skip the paper** — update the approved outline and remove dependent claims.
4. **Continue with abstract-level evidence only** — weaken the statement to the official abstract, add an `Abstract` locator and grade B; this is not permitted for critical claims.
5. **Deliver an evidence-limited draft** — retain visible warnings and do not label it verified or publication-ready.

A user waiver is not full-text verification. The key-materials gate remains binding after every later revision or material hash change.

### Output

Save the literature review to `_workspace/09_literature_review.md`:

```markdown
# {Paper Title}

## Abstract
{150-250 word abstract}

## 1. Introduction
{full text with {REF:paper_id} citations}

## 2. {Section Title}
{full text}
...

## N. Conclusion
{full text}

## References
{auto-generated from cited BibTeX entries}

## AI Use and Human–AI Collaboration Disclosure
{default draft disclosure following shared/collaboration-protocol.md; use explicit pending markers rather than invented claims}

---
## Writing Notes
- Citations used: N
- [CITATION NEEDED] placeholders: N
- Sections requiring user review: [list]
- Inaccessible papers cited: [list with decisions]
```

### Quality Gates

- [ ] All sections written per outline
- [ ] Zero fabricated citations (every `{REF:paper_id}` maps to a verified canonical paper record)
- [ ] Critical claims pass the key-materials gate and carry grade-A evidence
- [ ] Citation density appropriate throughout
- [ ] Critical analysis present (not just summaries)
- [ ] [CITATION NEEDED] and [FULL TEXT REQUIRED] placeholders clearly flagged and never silently removed
- [ ] AI disclosure included by default, synchronized to actual work, and explicitly brought to the user's attention
- [ ] Collaboration log and draft revision updated
- [ ] Writing notes section complete
