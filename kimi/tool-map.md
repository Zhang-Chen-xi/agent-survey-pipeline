# Local Capability Map

> Probe capabilities at the start of each run. This map describes routing policy, not a guarantee that every connector is authorized or reachable.

| Capability | Preferred local route | Fallback / limit | Gate |
|---|---|---|---|
| Cross-disciplinary discovery | Web search plus Scholar | Crossref or Semantic Scholar API; record source coverage and rate-limit degradation | None for read-only public search |
| Biomedical discovery | PubMed; bioRxiv/medRxiv for preprints | Publisher or Europe PMC public pages | None for read-only public search |
| Metadata enrichment | Crossref plus source-specific scholarly metadata | Resolve identifiers independently; API output is a clue until title/identity binding is checked | None for read-only public APIs |
| Chinese literature | Public metadata search with Chinese queries | CNKI or other authenticated sites only through the real browser; no bypass of paywalls | `browser_control` for browser operation |
| Metaso | Not assumed in the local baseline | Record `metaso_mcp: unavailable`; do not invent Metaso results | `connector_changes` before adding a connector |
| arXiv | Public arXiv API or page over HTTPS | Web search and DOI/metadata lookup | None for read-only public access |
| PDF acquisition | arXiv, PubMed Central, publisher OA, Unpaywall, repository copies | User-supplied PDF or explicit `unverified` full-text state; never claim a downloaded HTML page is PDF | Browser gate only if browser interaction is needed |
| PDF extraction | Local `pdftotext`, pypdf, or pdfplumber | Preserve extraction warnings; scanned PDFs may need OCR | None for local files |
| Bibliography | `scripts/migrate_references.py`, `generate_bib.py`, `verify_bib.py` | Strict schema failure is preferable to partial silent output | None for local processing; network verification respects API limits |
| DOCX delivery | Existing Word document capability | Generated source DOCX plus read-back; built-in headings and automatic TOC required | None for local output |
| PDF delivery | Existing PDF capability; LaTeX only when already appropriate | DOCX-based route if no LaTeX stack is present | `dependency_install` before adding tools |
| Statistical analysis | Existing managed Python; R when appropriate | Keep code, data lineage, and actual output with the project | `dependency_install` before adding packages |
| Persistent knowledge base | Project-local Markdown/BibTeX structure | Keep disabled when only a one-off survey is requested | `library_write` |
| AiraXiv public reads | Probe existing MCP; `get_api_key_info` for account/capability state when external review is being considered | Public paper/review/comment queries are read-only; unavailable authentication stays an error | `connector_changes` before adding/changing the connector |
| AiraXiv submission/update | `modules/18-airaxiv-review.md`; two-step PDF upload then `submit_paper` or `update_paper` | Consent precedes `create_upload` or any content transfer; one exact PDF hash/version/target per authorization; public-release copy and current quota required | `external_submission` for every new submission, version, retry, or comment |
| Optional extension adapters | `modules/19-extension-interface.md`; probe MCP, CLI, local skill, then authorized browser fallback | Candidates in `docs/roadmap/integration-candidates.md` are not installed capabilities; preserve evidence and disclosure contracts | Union of connector/install/browser/library/external/background gates as applicable |
| External push / submission (non-AiraXiv) | Not part of normal local migration | Require a separate operation-specific request, exact target/artifact, and disclosure warning | `external_submission` |
| Background monitoring | Not required by the pipeline | Create only for an explicit recurring or delayed user request; no implicit AiraXiv polling | `background_monitor` |

## Local Baseline Policy

- Use the existing Python and document capabilities before considering Node-based or system-level alternatives.
- Do not install `pandoc`, LibreOffice, LaTeX, or npm/Python packages merely to satisfy a checklist. Install only when the selected route needs them and the user approves.
- Honor existing network proxy configuration if present, but do not change system or connector configuration implicitly.
- Keep API keys out of JSON, Markdown, logs, Git, and long-term memory. Use environment variables or prompt at the moment of need.
- Record unavailable sources in `degradation_log`; never convert connector absence into a claim that a paper does not exist.
