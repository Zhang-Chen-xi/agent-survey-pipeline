# Anti-Hallucination Rules

> Cross-cutting protocol for preventing, detecting, and handling AI hallucination in academic writing.

## Core Principle

**"Rather cite 45 verified papers than 50 with 5 hallucinated."**

## Rules for Writing Modules

### Rule 1: No Citation Without Verification
Before writing ANY `{REF:paper_id}` citation:
1. Confirm `paper_id` exists in the canonical v2 literature envelope
2. Confirm the entry has `verification_status: VERIFIED` or `CORRECTED`
3. If not found or not verified, write `[CITATION NEEDED]` instead
4. Convert to `\cite{bibkey}` or `[N]` only during delivery rendering; an unknown `paper_id` must fail the build

### Rule 2: No Invented Statistics
Before writing ANY numerical claim:
1. Confirm the number comes from a verified source (paper, database, official statistic)
2. If the exact number is unavailable, use qualitative language:
   - ✅ "Studies have shown significant improvement"
   - ❌ "Studies show a 73.2% improvement" (unless verified)

### Rule 3: No Invented Methodology Details
Before describing ANY method:
1. Confirm details in a claim-specific evidence record with a verbatim source quote and locator.
2. Treat a paper wiki as an index only; follow its link back to the readable original before making the claim.
3. If details are uncertain or the relevant main text/supplement is unavailable, use the appropriate evidence/full-text placeholder rather than a wiki-only description.

### Rule 4: No Invented Quotes
NEVER create fake quotes attributed to papers. Only quote text you have actually read from the source.

### Rule 5: Transparent Uncertainty
When uncertain about a claim:
- Use hedging: "appears to", "has been reported to", "according to [author]"
- Add verification note: `[VERIFICATION NEEDED: claim about X]`
- Never present uncertain information as established fact

### Rule 6: Evidence Grade Matches Claim Weight (v2.0)
A claim's evidence must reach the grade its weight demands — see `evidence-protocol.md` §2:
- Critical claims (central results, quantitative conclusions, priority/novelty assertions) require **grade A**: a verbatim quote from retrieved full text with a page/section locator.
- Abstract-only evidence (**grade B**) may support only what the abstract literally states, and must carry an `Abstract` locator.
- Cross-citation hearsay (**grade C**) must be labeled as reported-by-source, never presented as confirmed fact.
- A real, metadata-verified paper whose full text we never retrieved cannot back an A-grade claim.

## Detection Checklist

After writing any section, self-check:

- [ ] Every `{REF:paper_id}` maps to a verified canonical paper record; rendered `\cite{}` / `[N]` citations preserve that mapping
- [ ] No statistics without source attribution
- [ ] No methodology claims not found in cited papers
- [ ] No quotes that I cannot trace to a source
- [ ] No "perfect" papers that conveniently support every claim (possible confirmation bias)
- [ ] Contradictory evidence acknowledged where it exists
- [ ] Every critical claim carries grade-A evidence (verbatim quote + locator), or was rephrased/omitted
- [ ] Every required main text and claim-relevant supplement is represented in the materials manifest and passes its readability/identity checks
- [ ] No DOI/PMID written into records without independent identifier-binding confirmation
- [ ] No internal or external AI reviewer statement is used as scientific evidence or as a substitute for source verification

## Handling [CITATION NEEDED] Placeholders

At the end of each writing session:
1. Collect all `[CITATION NEEDED]` markers
2. For each, search for a real verified paper that could fill the gap
3. If found: add to references, verify, and replace the placeholder
4. If not found: flag for user attention in the Writing Notes section
5. Never silently remove a placeholder — either replace it or keep the flag

## Post-Writing Audit

After completing the full manuscript:
1. Extract all citations
2. Cross-check against `_workspace/05_verification_report.md`
3. Flag any citation that was added after verification (needs re-verification)
4. Run Module 05 verification cascade on any new references
5. Report final citation statistics:
   ```
   Citation Audit:
   - Total citations: N
   - Pre-verified: N (X%)
   - Newly added and verified: N
   - Unverified: N (flagged for review)
   - Removed hallucinations: N
   ```
