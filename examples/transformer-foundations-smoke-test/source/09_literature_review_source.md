# 从 Transformer 到少样本语言模型：三篇开放获取论文的证据化验收样例

> 本文是 Agent Survey Pipeline 的端到端验收夹具，仅覆盖三篇指定论文，不构成完整综述、系统性综述或领域历史梳理。

## 摘要

本样例以 Transformer、BERT 与 GPT-3 三篇开放获取论文为对象，检验文献身份绑定、全文下载、逐页文本提取、A 级证据记录、引用渲染及 DOCX／PDF 交付流程。三篇论文分别呈现注意力架构、双向预训练表示和不依赖梯度更新的少样本评测方式。本文只依据已获取全文作出有限比较，并将所有关键论断绑定到第 1 页摘要中的逐字证据；它不推断三篇论文之外的完整技术演进，也不将检索或二级 API 失败解释为文献不存在。

**关键词：** Transformer；BERT；GPT-3；双向预训练；少样本学习；证据核验

## 1 验收范围与证据方法

本验收使用 arXiv 摘要页与 Atom API 核对题名、作者和 arXiv 标识，随后下载三篇 PDF 并提取全文。Transformer、BERT 和 GPT-3 分别对应 15、16、75 页，均获得非空文本。每条关键论断均要求 A 级证据，即全文中的逐字引文及页码、章节定位。BERT 为双栏排版，因此额外保留按阅读顺序提取的文本，避免栏间内容混入引文。

二级校验还揭示了标题匹配的局限：Transformer 的 Crossref 候选 DOI 是 2025 年重复登记版本，GPT-3 的候选 DOI 则属于不同作者的 2026 年书章，二者均未写入原始论文记录。BERT 的 DOI 经题名、作者与年份绑定后，确认对应 2019 年 NAACL 正式发表版本。Semantic Scholar 返回 HTTP 429，本验收没有继续重试，也没有把这一网络状态用于判断论文真伪。

## 2 架构与预训练范式

### 2.1 Transformer：以注意力替代循环与卷积

Vaswani 等人提出的 Transformer 被原文定义为一种仅基于注意力机制的新架构，并明确摒弃循环和卷积结构{REF:p_0001}。这一论断限定了本文对该架构的讨论范围：重点是信息依赖关系如何通过注意力建立，而不是把所有后续模型简化成同一种实现。

### 2.2 BERT：联合左右上下文的预训练表示

BERT 的摘要说明，其预训练表示从未标注文本出发，在所有层中联合利用左侧与右侧上下文{REF:p_0002}。与仅按单向上下文描述语言模型的方式相比，这一设计目标把双向上下文置于预训练表示的核心位置。本文不进一步复述其榜单数值，因为本验收要验证的是论断—证据绑定，而不是结果表覆盖率。

### 2.3 GPT-3：通过文本交互进行少样本评测

GPT-3 的摘要明确说明，在所有任务上均不执行梯度更新或微调，任务与少样本示例完全通过文本交互给定{REF:p_0003}。因此，本样例将“少样本”限定为这种评测与交互方式，不把它误解为对模型参数进行少量梯度更新。

## 3 综合讨论

将三篇论文放在同一验收语料中，可以从三个不同层次组织讨论：Transformer 提供架构层面的论述，BERT 聚焦双向预训练表示，GPT-3 则展示任务与示例通过文本交互给定的少样本评测。这里的“层次”是本文为比较而采用的分析框架，不是对完整技术历史的断言。

三篇文献也提示，在综述写作中应区分架构描述、训练目标和推理时的任务设定。若只依据标题或二手引用，很容易把这些不同问题压缩成“模型规模不断扩大”的单一叙事。逐字证据的价值正在于限制写作者可声称的范围：本文只比较原文明确支持的三个方面，不据此推断其他模型的能力或后续领域格局。

## 4 证据核验记录

### 4.1 Transformer — A 级证据

- **文献标识：** p_0001，arXiv:1706.03762v7
- **定位：** 第 1 页，Abstract
- **逐字引文：** “We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely.”
- **支持范围：** 第 2.1 节关于仅依赖注意力并摒弃循环与卷积的表述。

### 4.2 BERT — A 级证据

- **文献标识：** p_0002，arXiv:1810.04805v2；正式发表版本 DOI：10.18653/v1/N19-1423
- **定位：** 第 1 页，Abstract
- **逐字引文：** “unlabeled text by jointly conditioning on both left and right context in all layers.”
- **支持范围：** 第 2.2 节关于联合左右上下文的表述；引文采用阅读顺序提取，保留原文措辞。

### 4.3 GPT-3 — A 级证据

- **文献标识：** p_0003，arXiv:2005.14165v4
- **定位：** 第 1 页，Abstract
- **逐字引文：** “For all tasks, GPT-3 is applied without any gradient updates or ﬁne-tuning, with tasks and few-shot demonstrations speciﬁed purely via text interaction with the model.”
- **支持范围：** 第 2.3 节关于无梯度更新、无微调及文本交互的表述；引文保留 PDF 中的连字字符。

## 5 验收结论与边界

本样例完成了从公开元数据检索到本地交付的闭环。三篇论文均通过 arXiv 身份绑定，三篇 PDF 均通过文件头与非空文本检查，三条关键论断均通过逐字证据检索。引用源稿仅使用稳定的 paper_id，交付前再编译为顺序编号。

验收同时发现并经受了三类异常：BERT 默认下载地址失败后通过明确版本地址恢复；Windows 全文提取需要显式指定 UTF-8，双栏 PDF 需要阅读顺序文本；标题相同的 Crossref 候选 DOI 不能自动视为同一论文。以上结果证明的是本流水线在指定样例上的行为，不证明其在所有数据库、版式或网络条件下都能获得相同成功率。

## 参考文献

[1] VASWANI A, SHAZEER N, PARMAR N, et al. Attention Is All You Need[EB/OL]. arXiv:1706.03762v7, 2017[2026-12-17]. https://arxiv.org/abs/1706.03762v7.

[2] DEVLIN J, CHANG M W, LEE K, et al. BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding[C]//Proceedings of the 2019 Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies, Volume 1. 2019: 4171-4186. DOI: 10.18653/v1/N19-1423. arXiv:1810.04805v2.

[3] BROWN T B, MANN B, RYDER N, et al. Language Models are Few-Shot Learners[EB/OL]. arXiv:2005.14165v4, 2020[2026-12-17]. https://arxiv.org/abs/2005.14165v4.
