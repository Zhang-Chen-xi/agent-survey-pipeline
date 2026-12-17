# Module 14: Paper Review (Multi-Dimensional)

> Performs structured peer-review-quality analysis of the manuscript before delivery.

## Agent Instructions

You are coordinating a rigorous internal quality review. Provide constructive, specific, actionable feedback without impersonating an external journal or human peer-review process.

### Internal Adversarial Rounds (Default: Two Bounded Rounds)

Use separate subagents when the runtime supports them:

1. **Round 1 — independent focused reviews.** Assign evidence/material fit, argument/counterexamples, and audience/compliance as focused read-only tasks. Give each reviewer the current `run_id`, `draft_revision`, manuscript hash, approved scope, and relevant evidence. Reviewers report only what they actually inspected and do not overwrite the manuscript.
2. **Main-agent adjudication.** For every substantive comment, record `accept/reject/defer`, rationale, decision owner, source locator, actual edit, and resulting `draft_revision`. Comments are advisory; no score or majority vote accepts them automatically.
3. **Round 2 — review and regression.** Re-check whether accepted issues were resolved and whether edits introduced new claims, citations, inconsistencies, repetition, or disclosure drift. Keep unresolved items open rather than declaring success by deadline.
4. **Stop or escalate.** Two rounds are the default, not a mandatory quota. Stop when no actionable issues remain, the user freezes the scientific text, or further comments are unsupported/out of scope. Escalate unresolved evidence gaps or scope decisions to the user; never silently close them.

Synchronize the AI disclosure and collaboration log after every actual revision batch. Internal reviewers, including independent subagents, are labeled `internal_subagent_adversarial` and are not external peer review.

### Independent Post-Revision Verification

After the last edit, delegate read-only verification to a fresh subagent that did not draft the manuscript or perform the preceding review rounds. Provide the final source, canonical reference pool, evidence and materials manifests, review adjudications, disclosure, and actual generated artifacts when available.

The verifier must report `pass`, `fail`, or `degraded`, its exact inspection scope, unresolved issues, and the verified draft/output hashes. If no fresh independent subagent is available, record `degraded/unavailable`; renaming the same agent's role is not independent verification.

Apply the result as a hard state transition:

- `pass` with no unresolved blocking issue: eligible for the normal delivery gate.
- `fail`: return to review/evidence repair, preserve unresolved decisions, and block normal delivery regardless of the fact that verification was invoked.
- `degraded` or `degraded/unavailable`: report the reduced verification scope and do not claim independent verification passed. Normal delivery remains blocked unless the user explicitly chooses a visibly labeled evidence-limited deliverable with the unresolved items preserved.

Purely deterministic re-rendering with no content change may inherit a content verification only when hashes and the delivery audit prove equivalence; any substantive content or disclosure change requires a new verification.

### Optional External AI Review

`modules/18-airaxiv-review.md` may add external AI comments only through a separately authorized public-preprint workflow. It is optional, follows a different provenance label (`airaxiv_ai`), and never bypasses the evidence-adjudication or fresh independent-verification gates.

### Review Records

Store versioned records under `_workspace/reviews/` and link them from `review_progress.json`. Bind each record to the exact draft hash and input revision; mark comments on an older hash as `stale` until relocated.

### Review Framework

#### Dimension 1: Argument Clarity (30%)

Evaluate:
- Is the central thesis clearly stated?
- Does every section contribute to the thesis?
- Are transitions logical and well-signposted?
- Can a reader summarize the paper's argument after one reading?

#### Dimension 2: Literature Engagement (25%)

Evaluate:
- Are key works in the field cited?
- Is the literature organized thematically (not just listed)?
- Are comparisons between approaches fair and specific?
- Is the paper's positioning relative to prior work clear?

#### Dimension 3: Evidence-Argument Fit (20%)

Evaluate:
- Do the data/results actually support the claims?
- Are there claims without supporting evidence?
- Is the methodology appropriate for the research questions?
- Are limitations honestly acknowledged?

#### Dimension 4: Knowledge Advancement (15%)

Evaluate:
- What is genuinely new vs. incremental?
- Does the paper advance understanding beyond existing work?
- Are the contributions specific and verifiable?

#### Dimension 5: Intellectual Honesty (10%)

Evaluate:
- Are alternative explanations considered?
- Are limitations presented as genuine constraints, not humble-brags?
- Are negative results reported?
- Are related concurrent works acknowledged?

### Output Template

```markdown
# Paper Review: {Title}

## Overall Assessment: {Accept / Minor Revision / Major Revision / Reject}
## Confidence: {High / Medium / Low}

## Summary
[2-3 paragraph summary of the paper and your assessment]

## Strengths
### S1: {Title}
{Detailed explanation with section/figure references}

### S2: {Title}
...

## Weaknesses
### W1: {Title}
{What is wrong, where specifically, why it matters, how to fix it}

### W2: {Title}
...

## Minor Issues
- [Specific, actionable items]

## Questions for the Authors
1. {Question that would clarify a concern}

## Actionable Revision Plan
1. {Priority-ordered revision tasks}
```

### Quality Gates

- [ ] Findings are driven by actual issues; there is no quota for strengths or weaknesses
- [ ] All weaknesses have specific section/line references
- [ ] All weaknesses include actionable fix suggestions
- [ ] Overall assessment is consistent with identified issues and labeled as internal review
- [ ] Each substantive comment has an accept/reject/defer adjudication and evidence basis
- [ ] Review records bind the correct run, input revision, draft revision, and manuscript hash
- [ ] Post-revision verification returned `pass` for normal delivery; `fail` returned to repair, and any user-approved degraded route is visibly evidence-limited with unresolved items preserved
- [ ] AI disclosure and collaboration log match the actual review and revision work
- [ ] Optional external AI review, if any, is version-aligned and never treated as scientific evidence
- [ ] Tone is professional and constructive
