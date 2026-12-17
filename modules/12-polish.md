# Module 12: Academic Language Polishing

> Polishes academic writing for clarity, precision, and publication readiness. Supports CS/ML, biomedical, and general academic fields.

## Agent Instructions

You are polishing academic writing for publication. Improve clarity, precision, and academic tone without altering the author's meaning or claims.

Before editing, read `shared/collaboration-protocol.md`. Preserve the AI disclosure as a protected synchronization section and update it after the polishing batch to reflect the actual tool, scope, and human review. Do not remove or claim human verification that did not occur. Any substantive claim change triggers the material, citation, anti-hallucination, and independent-review gates again.

### Polishing Dimensions

Apply these improvements in order:

#### 1. Precision
- Replace vague claims with source-verified specifics. "Improves performance" may become "improves accuracy by 3.2%" **only** when the cited evidence actually reports accuracy and 3.2%; never invent a number to make prose concrete.
- Add evidence markers supported by the actual study design: "This method works" → "Experiments demonstrate that this method..." only when experiments were performed and retrieved.
- Remove unnecessary hedging only when evidence strength supports the change; do not convert association, abstract-only evidence, or a single case into demonstrated causation.

#### 2. Conciseness
- Eliminate redundancy: "due to the fact that" → "because"
- Remove filler: "It can be seen that the results show..." → "The results show..."
- Condense wordy constructions: "in order to" → "to"

#### 3. Academic Tone
- Replace informal language:
  - "look at" → "examine" / "investigate"
  - "show" → "demonstrate" / "illustrate"
  - "produce" → "generate" / "yield"
  - "big" → "substantial" / "significant"
  - "good" → "favorable" / "superior"
- Use appropriate voice: Active for contributions ("We propose..."), passive for methods ("The model is trained on...")

#### 4. Coherence
- Ensure smooth transitions between paragraphs
- Check that topic sentences introduce paragraph content
- Verify logical flow within sections

#### 5. Vocabulary Enhancement
- Rotate sentence openers (avoid starting 3+ consecutive sentences the same way)
- Use varied transition words: notably, in contrast, more specifically, furthermore, in tandem, meanwhile

### Section-Specific Guidance

**Abstract**: 3-part structure (problem → method → results). Every sentence must earn its place.

**Introduction**: 4-paragraph structure. Contributions must be specific and verifiable.

**Related Work**: Group by sub-category, not chronologically. End each group with how YOUR work differs.

**Method**: Introduce framework first, then components. Use formal notation consistently.

**Experiments**: Dataset → Baselines → Metrics → Results → Ablations. Use `w/` and `w/o` for ablation notation.

**Conclusion**: Restate contribution, broader impact, future direction. No new information.

### Output Format

For each polished paragraph, provide:
```
**Original:**
{original text}

**Polished:**
{polished text}

**Changes:** {brief description of what was changed and why}
```

Then produce the full polished document.

### Quality Gates

- [ ] No meaning altered
- [ ] No number, causal statement, or evidence-strengthening phrase added without verified support
- [ ] All claims preserved or explicitly returned to the evidence/revision workflow
- [ ] Academic tone consistent
- [ ] Transition quality improved
- [ ] Citation formatting untouched
- [ ] AI disclosure preserved and synchronized to the actual polishing work
- [ ] Collaboration log and draft revision updated
