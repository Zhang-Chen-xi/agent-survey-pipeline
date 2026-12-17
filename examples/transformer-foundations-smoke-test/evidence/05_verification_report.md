# Citation and Evidence Verification Report

## Gate Result

- Primary arXiv identity verification: **3/3 VERIFIED**.
- Full text available with non-empty extraction: **3/3** (15, 16, and 75 pages).
- Critical claims with verbatim A-grade evidence: **3/3**.
- Confirmed TF/IH fabrications: **0**.
- Gate: **PASS** for this three-paper smoke test only; no comprehensive-review claim.

## Identifier Binding Review

### p_0001

- Candidate DOI: `10.65215/ysbyhc05`
- Decision: **REJECTED_AS_CANONICAL_DOI**
- Reason: The candidate repeats the paper title and authors but is a 2025 posted-content registration, not the original 2017 arXiv/NeurIPS work. Keep arXiv:1706.03762v7 as the canonical identifier and do not import this DOI.
- Binding source: https://api.crossref.org/works/10.65215/ysbyhc05

### p_0002

- Candidate DOI: `10.18653/v1/N19-1423`
- Decision: **ACCEPTED_PUBLISHED_VERSION_DOI**
- Reason: Exact title and full author list match; first author is Jacob Devlin; the 2019 NAACL publication is within the protocol's one-year version tolerance relative to the 2018 arXiv record.
- Binding source: https://api.crossref.org/works/10.18653/v1/N19-1423

### p_0003

- Candidate DOI: `10.65525/svup.9788199778009.2026.224-230`
- Decision: **REJECTED**
- Reason: The title matches, but the author, year, and publication type do not match Brown et al. (2020). Do not import this DOI.
- Binding source: https://api.crossref.org/works/10.65525/svup.9788199778009.2026.224-230

## Secondary API Degradation

- Semantic Scholar returned HTTP 429 for all three secondary checks. No result was used, no tight retry was made, and this is not evidence of fabrication.
- The original title-only report is preserved as `05_crossref_s2_verification.json` for audit only. The gate uses the stricter `05_crossref_s2_verification_v2.json` result together with `05_identifier_binding_review.json`.

## A-Grade Evidence

### ev_p_0001_abstract_01 — p_0001

- Claim: Transformer 仅依赖注意力机制，并明确摒弃循环与卷积结构。
- Locator: page 1, Abstract
- Source: `_evidence/text/p_0001_pages/page_001.txt`
- Verbatim quote: “We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely.”
- Check: quote found verbatim in the retrieved full-text evidence file.

### ev_p_0002_abstract_01 — p_0002

- Claim: BERT 的预训练表示联合利用左侧与右侧上下文。
- Locator: page 1, Abstract
- Source: `_evidence/text/p_0002_reading_order_pages/page_001.txt`
- Verbatim quote: “unlabeled text by jointly conditioning on both left and right context in all layers.”
- Check: quote found verbatim in the retrieved full-text evidence file.

### ev_p_0003_abstract_01 — p_0003

- Claim: GPT-3 的少样本评测不执行梯度更新或微调，任务与示例通过文本交互给定。
- Locator: page 1, Abstract
- Source: `_evidence/text/p_0003_pages/page_001.txt`
- Verbatim quote: “For all tasks, GPT-3 is applied without any gradient updates or ﬁne-tuning, with tasks and few-shot demonstrations speciﬁed purely via text interaction with the model.”
- Check: quote found verbatim in the retrieved full-text evidence file.
