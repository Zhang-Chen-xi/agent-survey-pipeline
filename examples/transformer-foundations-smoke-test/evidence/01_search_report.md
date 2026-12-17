# Literature Search Report — Smoke Test

## Search Parameters

- Topic: Transformer 架构、双向预训练与少样本语言模型
- Date: 2026-12-17
- Scope: 3 篇指定 arXiv 开放获取论文；不是完整或系统性综述
- Sources: arXiv Web Search、arXiv 摘要页、arXiv Atom API
- Total results: 3 → 3 after identifier binding; no duplicates

## Verified Corpus

1. **Attention Is All You Need** — Vaswani et al., 2017, arXiv:1706.03762v7.
   - Identity binding: exact title and author list matched between arXiv abstract page and API.
   - Sources: https://arxiv.org/abs/1706.03762 and https://export.arxiv.org/api/query?id_list=1706.03762,1810.04805,2005.14165
2. **BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding** — Devlin et al., 2018, arXiv:1810.04805v2.
   - Identity binding: exact title and author list matched between arXiv abstract page and API.
   - Sources: https://arxiv.org/abs/1810.04805 and the same combined API query.
3. **Language Models are Few-Shot Learners** — Brown et al., 2020, arXiv:2005.14165v4.
   - Identity binding: exact title and full 30-author API record checked; abstract page displays a truncated author list.
   - Sources: https://arxiv.org/abs/2005.14165 and the same combined API query.

## Search Gaps and Degradation

- No Metaso, CNKI, Web of Science, Scopus, or paywalled source was used; this is an intentional smoke-test boundary.
- Browser control and connector changes remained disabled.
- No claim of complete field coverage is made.
