# Windows + Kimi Work 快速部署与验证指南

> 目标：新 Windows 电脑安装 Kimi Work 后，通过本分支在几分钟内完成核心流水线自检；需要真实全文验收时，再运行三篇 arXiv 开放获取论文的在线检查。提示词和文本规范是主体，脚本只承担可重复的结构校验。

## 1. 本分支包含什么

- `kimi/`：Agent 入口、工具映射、配置与研究项目模板。
- `modules/`、`shared/`：检索、证据、写作和交付提示词。
- `scripts/`：v2 数据迁移、BibTeX、引用渲染、DOI 绑定和部署检查脚本。
- `tests/`：离线回归测试。
- `examples/transformer-foundations-smoke-test/`：三篇公开论文的源稿、最终短综述、BibTeX、证据记录及 DOCX／PDF 成果。
- `docs/deployment/validation-report.md`：本次真实 Windows + Kimi Work 验收记录。

示例不包含 API 密钥、个人邮箱、私有文献、个人配置或本机用户目录。原始论文 PDF 不随仓库分发，在线验证时从 arXiv 重新下载。

## 2. 前置条件

必需：

1. Windows 版 Kimi Work。
2. Git。
3. Python 3.10 或更高版本；Kimi Work 自带的管理 Python 即可。
4. 可写的非云同步目录，例如 `%USERPROFILE%\Projects`。

在线全文验收另需：

- `pdftotext` 在 `PATH` 中，用于 PDF 文本提取。
- 能访问 `arxiv.org` 和 `export.arxiv.org`。

可选：

- `pdftoppm`：PDF 页面预览。
- Node.js：Word 或 HTML→PDF 工具需要时使用。
- Playwright：仅 HTML→PDF 路线需要；不要因为一个 PDF 就全局安装。
- AiraXiv MCP：仅在用户选择可选公开外审时探测；不属于部署必需能力，离线验证绝不真实上传。
- 其他 MCP／CLI／本地技能：按 `modules/19-extension-interface.md` 逐项探测，路线图中的候选不视为已安装。

不要默认把仓库或研究数据放进 OneDrive、Google Drive、Dropbox 等同步目录。盘符不代表本地性，例如本机实测中 `G:` 实际是 Google Drive。

## 3. 获取本分支

在 Git Bash、PowerShell 或 CMD 中执行：

```bash
mkdir "%USERPROFILE%\Projects"
cd "%USERPROFILE%\Projects"
git clone --branch deploy/kimi-work-windows-v1 --single-branch https://github.com/Zhang-Chen-xi/agent-survey-pipeline.git
cd agent-survey-pipeline
```

Git Bash 路径写法：

```bash
mkdir -p "$USERPROFILE/Projects"
cd "$USERPROFILE/Projects"
git clone --branch deploy/kimi-work-windows-v1 --single-branch https://github.com/Zhang-Chen-xi/agent-survey-pipeline.git
cd agent-survey-pipeline
```

如果完整克隆遇到连接重置，可使用浅克隆减少首包数据，之后网络恢复再补全历史：

```bash
git clone --depth 1 --branch deploy/kimi-work-windows-v1 --single-branch https://github.com/Zhang-Chen-xi/agent-survey-pipeline.git
cd agent-survey-pipeline
git fetch --unshallow origin deploy/kimi-work-windows-v1
```

## 4. 一分钟离线验证

```bash
python scripts/verify_windows_setup.py
```

脚本会在系统临时目录创建独立报告，不写入 OneDrive，也不访问网络。验证内容：

- Python 版本和部署包完整性。
- v2 文献池、3 条 BibTeX 生成。
- `paper_id` 引用渲染。
- 未知 `p_9999` 阻断且无部分输出。
- 六项权限默认关闭，外审／协作／扩展路线不预置许可。
- 关键材料、默认 AI 披露、内部对抗审稿、独立验证和 AiraXiv 公开风险条款的离线契约检查。
- 全部离线单元测试。

成功标志：

```text
"result": "PASS"
```

报告位置由命令输出中的 `output_dir` 给出，文件名为 `deployment-check.json`。

## 5. 三篇论文在线全文验证

确认 `pdftotext` 可用后执行：

```bash
pdftotext -v
python scripts/verify_windows_setup.py --online
```

在线检查额外完成：

1. arXiv API 题名和标识绑定。
2. 下载 Transformer、BERT、GPT-3 三篇 PDF。
3. BERT 默认地址失败时，使用明确的 v2 PDF 地址回退。
4. 校验 PDF 文件头。
5. 显式使用 UTF-8 提取第 1 页；BERT 使用阅读顺序模式。
6. 逐字核对三条 A 级证据。

此步骤只进行公开只读访问，不需要账号、浏览器控制或 API 密钥。失败状态为 `ERROR`，不会被解释成论文不存在。

## 6. 在 Kimi Work 中启动研究项目

1. 阅读 `kimi/ENTRY.md`。
2. 在非同步目录建立新的研究项目，例如 `%USERPROFILE%\ResearchProjects\<topic>`。
3. 复制 `kimi/project-AGENTS.template.md` 为项目根目录的 `AGENTS.md`，合并已有项目规则，不能覆盖用户原文。
4. 以 `kimi/review_config.example.json` 创建 `review_config.json`，确认主题、范围和输出目录。
5. 以 `kimi/review_progress.example.json` 创建 `_workspace/review_progress.json`。
6. 六项权限保持关闭；确需浏览器、安装、知识库写入或外部提交时，按具体操作单独授权。
7. 综述任务从 `survey-agent.md` 进入，其他论文从 `paper-agent.md` 进入。

不要直接使用示例中的固定 `run_id` 开展新项目；应生成新的运行标识并保留 `input_revision`。

## 7. DOCX 与 PDF 交付

### Word

优先使用 Kimi Work 的 Word 文档能力：

- 内置 `Heading 1/2/3`。
- 自动目录域及打开时更新域。
- 中文正文宋体，英文 Times New Roman。
- 页眉、页脚和当前页码。
- 生成后必须通过 DOCX 验证门，并实际渲染检查页面。

如果包装器找不到独立 `node.exe`，不要硬链接 Electron 主程序；实测该方式会引发 ICU 路径错误。优先使用正常 Node.js 安装，或在现有运行时支持时分别执行语法检查、静态检查、生成和独立 DOCX 验证。验证标准不能降低。

### PDF

优先使用现有 HTML→PDF 能力；没有浏览器栈时使用 ReportLab，不要仅为一个文件安装整套浏览器。

若确需临时安装 Playwright，应先获得依赖安装许可，并放在系统临时目录：

```bash
npm install --prefix "$LOCALAPPDATA/Temp/pdf-html-node" playwright --no-audit --no-fund
```

`PLAYWRIGHT_PATH` 必须指向包含 `playwright/` 的 `node_modules` 目录，而不是包目录本身：

```bash
export PLAYWRIGHT_PATH="$LOCALAPPDATA/Temp/pdf-html-node/node_modules"
export PLAYWRIGHT_CHROMIUM_PATH="<existing-chromium-executable>"
```

复用已有 Chromium 时可能出现版本不完全匹配警告，应以实际转换和逐页检查为准。PDF 必须执行 `inspect`，目录页内容较少可以是正常现象，但空白、裁切、乱码和引用缺失不能被忽略。

## 8. 实测问题与固定处理

| 问题 | 固定处理 |
|---|---|
| 完整 Git 克隆连接重置 | 用浅副本先完成工作，网络恢复后 `git fetch --unshallow`。 |
| v2 输入生成 0 条 BibTeX | 使用统一 `literature_schema.py`；旧格式先显式迁移，未知结构直接报错。 |
| BERT 默认 PDF 地址失败 | 使用 arXiv 返回的 `1810.04805v2` 明确版本地址。 |
| `pdftotext` 输出不是 UTF-8 | 总是添加 `-enc UTF-8`。 |
| 双栏 PDF 引文被栏间内容穿插 | BERT 等双栏论文增加 `-raw` 阅读顺序提取，并保留原始提取结果。 |
| Crossref 标题相同但 DOI 错误 | 同时核对标题、第一作者和年份；候选 DOI 必须独立绑定后才能写入。 |
| Semantic Scholar HTTP 429 | 记录 `error/degradation_log`，不紧密重试，不据此判断伪造。 |
| 目录样式 `TOC1/TOC2` 缺失 | 在 DOCX 中显式定义目录样式，再重新跑验证门。 |
| Playwright 已安装但仍提示找不到 | `PLAYWRIGHT_PATH` 指向 `node_modules` 根目录。 |
| 引用未知 ID | 构建失败，不删除、不忽略、不生成部分文件。 |

## 9. 验收标准

核心部署通过条件：

- 离线脚本返回 `PASS`。
- 全部单元测试通过。
- 在线模式下三篇 PDF 均有效，三条 A 级引文逐字匹配。
- 最终 Agent 交付还需 DOCX 验证通过、PDF inspect 无未解释异常、无 `{REF:...}` 残留。
- 权限默认关闭，一次性授权写入 `review_progress.json`，不把单次许可变成长期许可。
- 工作流契约检查通过只表示提示词和默认状态完整，不表示 AiraXiv、研飞、Zotero、科研通或任何候选技能已经安装、授权或在线验证。

本分支的证明范围是“指定 Windows 环境下的可重复部署与三篇论文验收”，不是所有数据库、网络、版式或 Kimi Work 版本都能获得相同结果。

## 10. 跨平台复用边界

提示词、JSON schema、证据协议和 Python 脚本不依赖 Windows 专有 API；部署脚本仅使用 Python 标准库和可选的 `pdftotext`。在其他桌面系统上可尝试用 `python3` 替换 `python`，用 `$TMPDIR` 或系统临时目录替换 `%LOCALAPPDATA%`，并改用 POSIX 路径。

但本分支只实际验证了 Windows + Kimi Work。macOS、Linux、其他 Node／Chromium 组合及不同 Word 渲染器的输出尚未实测，不应把“代码可移植”写成“部署已验证”。文档生成应始终通过对应平台的实际输出检查，不能复用本机的页数和视觉结论。

## 11. 课程论文实战复盘与可选外审

一次真实课程综述运行暴露了原流程的三个薄弱点：关键 PDF／补充材料提供过晚、内部审稿与外部评审的来源容易混淆、AI 披露若只在末尾补写就容易与实际操作脱节。对应改进已经接入：

- 初始化时显式索取关键主文和补充材料，并用 `_workspace/materials_manifest.json` 管理身份、版本、哈希、可读性和论断支持。
- `modules/14-review.md` 使用有限轮次的内部子代理对抗审稿；最后由未参与起草和前述审稿的新子代理独立验证。
- `modules/18-airaxiv-review.md` 将 AiraXiv 作为**可选公开预印本外审路线**，每次新投稿、版本更新、失败后的再次外发或公开评论都单独授权。
- `shared/collaboration-protocol.md` 让 AI 披露默认进入草稿，并随人机实际修改、审稿和公开发布同步。
- `modules/19-extension-interface.md` 和 `docs/roadmap/integration-candidates.md` 保留通用扩展边界及后续候选，不暗示候选工具已安装。

完整脱敏复盘见 `docs/deployment/course-paper-retrospective.md`。该复盘记录了一次有效运行，不构成多项目性能基准，也不把外部 AI 分数解释为论文质量、同行评审或实验有效性的保证。

**公开风险：**AiraXiv 上传不是私有审稿。即使先进入后台审核，论文和元数据之后仍可能公开并被第三方缓存、索引或复制；删除、撤回和新版本不能保证旧副本完全消失。课程论文应先由用户确认教师／机构口径。授权必须针对具体目标、PDF 哈希和版本，并在 `create_upload` 或任何内容离机前取得。上传前另建脱敏公开副本，剥离课程行政信息、学校封面和查重页；作者姓名与 AI 署名按用户明确的发表意图确认。

外部评审意见只能触发全文核查和修改建议，不能直接成为科学证据。若根据意见改稿，应重新执行材料、引用、反幻觉和独立验证门；如需再上传版本，则重新确认范围、额度、风险和文件哈希。默认不创建后台轮询任务。
