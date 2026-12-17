# Transformer 三篇论文公开验收示例

本目录保存 2026-12-17 Windows + Kimi Work 实测的脱敏成果，便于新电脑比较部署结果。

## 内容

- `data/`：v2 文献池和 BibTeX。
- `source/`：固定测试大纲、含 `{REF:paper_id}` 的源稿及数字引用成稿。
- `evidence/`：A 级证据、DOI 绑定、下载恢复和交付检查记录。
- `delivery/`：实际生成并检查过的 DOCX 与 PDF。
- `run_record.json`：脱敏后的历史运行状态和一次性安装许可。
- `review_config.example.json`、`review_progress.example.json`：供新项目使用的初始模板，不是历史完成状态。

## 重新验证

在仓库根目录执行：

```bash
python scripts/verify_windows_setup.py
python scripts/verify_windows_setup.py --online
```

第一条不联网，第二条从 arXiv 重新下载三篇论文并核对全文证据。原始 PDF 和全文转录不随仓库分发，因此包内的证据 JSON 不能替代新运行时的全文检查。

## 隐私与许可

示例只包含公开论文元数据、公开摘要引文、生成的短综述及机器校验记录，不包含个人邮箱、API 密钥、私有文件、浏览器会话或本机用户路径。论文版权和许可以原 arXiv 页面为准；本仓库不分发原始论文 PDF。
