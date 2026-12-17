# Module 04: Multi-Source PDF Download

> Downloads paper PDFs using a priority cascade across 10+ sources, with intelligent retry and fallback.

## Agent Instructions

You are downloading PDFs for all references in the enriched reference list. The goal is to maximize download success rate while respecting access restrictions.

### Pre-flight Check

- [ ] `_workspace/02_references.json` exists with enrichment data
- [ ] Output directory `_pdfs/` exists and is writable
- [ ] Canonical config loaded from `{output_dir}/review_config.json`
- [ ] The user has been explicitly asked for known key-paper PDFs and claim-relevant supplementary materials
- [ ] `_workspace/materials_manifest.json` is initialized under `shared/evidence-protocol.md` §9

### Tier 0 — User-Supplied Main Texts and Supplements

At the start of acquisition, ask:

> Please provide the key primary-paper PDFs and any supplementary appendices, protocols, tables, or data needed to support the central claims. If a key item cannot be supplied, choose whether to wait, replace/narrow the source scope, or continue with an explicitly evidence-limited draft.

For each supplied file:

1. Preserve the original; copy the working file into the non-synchronized project.
2. Bind title, authors, year, version, and identifiers to the intended `paper_id`; do not infer identity from filename alone.
3. Record source as user-supplied, acquisition notes, SHA-256, `material_id`, and main-text/supplement relationships in the materials manifest.
4. Validate by material type: PDFs require `%PDF-` plus non-empty usable extraction or rendered-page/OCR inspection; Office, CSV, HTML/JATS, images, and data files require the corresponding parser/read-back, OCR, schema, or content checks. A stored but unreadable file is not available full text.
5. Keep author-reported provenance separate from checks actually performed by the agent.

### Download Priority Cascade

For EACH reference that still needs a PDF, attempt sources in this order. Move to the next source only when the current one fails.

**Tier 1 — Direct open access (no authentication):**

| Priority | Source | URL Pattern | Condition |
|----------|--------|-------------|-----------|
| 1 | arXiv | `https://arxiv.org/pdf/{arxiv_id}.pdf` | Has arXiv ID |
| 2 | PubMed Central | `https://www.ncbi.nlm.nih.gov/pmc/articles/{pmcid}/pdf/` | Has PMC ID and is OA |
| 3 | Open Access PDF (from enrichment) | `enrichment.open_access_pdf` URL | Found during enrichment |
| 4 | Publisher OA | `https://doi.org/{doi}` → follow redirect to PDF | DOI resolves to OA paper |
| 5 | Unpaywall | `https://api.unpaywall.org/v2/{doi}?email={CROSSREF_MAILTO}` | Has DOI |

**Tier 2 — Institutional/preprint mirrors:**

| Priority | Source | URL Pattern | Condition |
|----------|--------|-------------|-----------|
| 6 | Semantic Scholar | PDF link from S2 API | S2 has PDF |
| 7 | DBLP | `https://dblp.org/search/publ/api?q={title}` → extract PDF link | CS papers |
| 8 | ResearchGate / Academia | Via web search: `"{title}" filetype:pdf` | General |
| 9 | University repository | Via web search: `"{title}" site:.edu pdf` | General |

**Tier 3 — Browser-based fallback (if browser automation available):**

| Priority | Source | Method | Condition |
|----------|--------|--------|-----------|
| 10 | CNKI | Browser automation on cnki.net | Chinese papers |
| 11 | Google Scholar PDF | Search Scholar, click [PDF] link | General |
| 12 | Publisher page | Navigate to DOI landing page, look for PDF link | Has DOI |

### Download Execution

For each source attempt:

```python
# Pseudocode
def download_pdf(reference, source):
    url = construct_url(reference, source)
    
    # Safety checks
    assert is_safe_url(url)  # No file://, no javascript:, no data:
    assert not is_private_ip(url)  # No 10.x, 172.x, 192.168.x
    
    response = http_get(url, timeout=30, follow_redirects=True)
    
    if response.status == 200:
        # Transport/container success only; full text remains pending unified intake.
        if response.content[:5] == b'%PDF-':
            filename = sanitize_filename(reference)
            save_to(f'_pdfs/{filename}.pdf', response.content)
            return DownloadResult(downloaded=True, container_valid=True,
                                  fulltext_status='pending_intake',
                                  source=source, path=filename)
    
    return DownloadResult(downloaded=False, container_valid=False,
                          fulltext_status='none', source=source, error=response.status)
```

### Unified Material Intake

Every acquisition route—user upload, helper script, direct HTTPS, repository, MCP, CLI, or authorized browser—produces only a raw candidate until it passes the same intake:

1. Bind title, authors, year, version, and identifiers to the intended `paper_id`.
2. Compute SHA-256 and register main-text/supplement/data relationships in `_workspace/materials_manifest.json`.
3. Set `container_valid` from file-format checks, `identity_verified` from metadata binding, and `text_readable` from extraction/parser/read-back checks as three distinct fields.
4. Set full text to `available` only when the relevant container, identity, and readability checks all pass. Otherwise retain `pending_intake`, `unreadable`, `identity_unverified`, or another explicit non-available state.
5. Link each supported claim to a verbatim evidence record and locator. Neither transport success nor `container_valid` is claim support.

The optional `scripts/download_pdfs.py` helper performs raw download/container acquisition only. Its `success` field must never be interpreted as completed identity verification, readable full text, or a passed materials gate.

### File Naming Convention

```
{first_author_last}_{year}_{first_title_word}.pdf
```

Examples:
- `zhang_2023_example.pdf`
- `smith_2022_attention.pdf`

For Chinese author names, use pinyin: `zhangsan_2023_yanjiu.pdf`

**Sanitization rules:**
- Lowercase
- Replace spaces with underscores
- Remove special characters except hyphens
- Truncate to 80 characters max
- Handle filename collisions by appending `_2`, `_3`, etc.

### Batch Download Strategy

For efficiency, process references in batches:

1. **Batch A — High confidence** (has DOI + OA indicator): Download first, highest success rate
2. **Batch B — Medium confidence** (has DOI, no OA indicator): Download with full cascade
3. **Batch C — Low confidence** (no DOI): Web search only, lower success rate expected

Run batches sequentially. Within each batch, download sequentially to respect rate limits.

### Progress Tracking

Report progress after each batch:

```
PDF Download Progress:
Batch A (High confidence): 25/28 downloaded (89%)
Batch B (Medium confidence): 8/12 downloaded (67%)
Batch C (Low confidence): 2/7 downloaded (29%)

Total: 35/47 downloaded (74%)

Failed downloads:
- [paper_id] Author et al. "Title" — All sources exhausted
- [paper_id] Author et al. "Title" — Paywalled, no OA version found
```

### Missing PDF Document Generation

For references where ALL download sources fail, generate a placeholder Word document:

Save to `_pdfs/MISSING_{paper_id}.docx` containing:

```
MISSING PAPER INFORMATION

Reference: [paper_id]
Title: {title}
Authors: {authors}
Year: {year}
Venue: {venue}
DOI: {doi or "Not available"}

Download Status: FAILED
Sources Attempted: [list all attempted sources and their failure reasons]

Suggested Actions:
1. Access via institutional library subscription
2. Request from authors via ResearchGate
3. Check if the paper is available through inter-library loan
4. Search for the paper on the publisher's website directly

Generated: {timestamp}
```

### Critical-Paper Blocking Rule

For a critical paper whose main text or necessary supplement remains unavailable, add an explicit pending user decision and retain the appropriate `[FULL TEXT REQUIRED:paper_id]` state. Generating a missing-paper document is a recovery record, not a successful download, a passed materials gate, or permission to write dependent A-grade claims.

### Safety Rules

1. **URL safety**: Only download from HTTP/HTTPS URLs. Reject `file://`, `javascript:`, `data:` schemes.
2. **No private IPs**: Reject URLs pointing to `10.x.x.x`, `172.16-31.x.x`, `192.168.x.x`, `127.x.x.x`, `localhost`.
3. **Content verification**: Verify the downloaded file starts with `%PDF-` magic bytes.
4. **File size limits**: Reject files > 200MB (likely not a paper) or < 1KB (likely an error page).
5. **No credential stuffing**: Never append user credentials to URLs.
6. **Rate limiting**: Add 500ms delay between downloads from the same domain.
7. **Respect robots.txt**: For Tier 2/3 sources, check robots.txt before downloading.

### Output

Save download manifest to `_workspace/04_download_manifest.json`:

```json
{
  "total_references": 47,
  "downloaded": 35,
  "failed": 12,
  "success_rate": "74%",
  "downloads": [
    {
      "paper_id": "p_0001",
      "filename": "zhang_2023_example.pdf",
      "source": "arxiv",
      "size_bytes": 1234567,
      "container_valid": true,
      "identity_verified": true,
      "text_readable": true,
      "fulltext_status": "available",
      "material_id": "m_0001",
      "materials_manifest_registered": true
    }
  ],
  "failed_references": [
    {
      "paper_id": "p_0005",
      "title": "Paywalled Paper",
      "attempted_sources": ["publisher", "unpaywall", "semantic_scholar", "web_search"],
      "failure_reasons": ["403 Forbidden", "No OA version", "No PDF link", "No results"]
    }
  ]
}
```

### Quality Gates

- [ ] Download manifest saved with separate container, identity, readability, and full-text states
- [ ] Every acquired file passes the same unified material intake regardless of source
- [ ] All available full texts are registered in the materials manifest with SHA-256 and material relationships
- [ ] `container_valid` or helper-script `success` is never treated as identity verification or claim support
- [ ] Missing paper documents generated for failures and critical gaps remain pending user decisions
- [ ] Success rate reported as transport/container acquisition, distinct from usable-full-text rate
- [ ] Failed references clearly documented with recovery suggestions
