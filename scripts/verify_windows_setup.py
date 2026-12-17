#!/usr/bin/env python3
"""Verify a Windows/Kimi Work deployment with offline and optional online checks.

Default (offline, no credentials or network):
    python scripts/verify_windows_setup.py

Full arXiv smoke test:
    python scripts/verify_windows_setup.py --online

Use --output-dir to keep a report. Otherwise a unique directory is created under
the system temporary directory, not under OneDrive or the repository.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import xml.etree.ElementTree as ET

REPO_ROOT = Path(__file__).resolve().parents[1]
EXAMPLE_ROOT = REPO_ROOT / "examples" / "transformer-foundations-smoke-test"
ARXIV_API = "https://export.arxiv.org/api/query?id_list=1706.03762,1810.04805,2005.14165"
PDF_NAMES = {
    "p_0001": "vaswani_2017_attention.pdf",
    "p_0002": "devlin_2018_bert.pdf",
    "p_0003": "brown_2020_language.pdf",
}


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def run(command: list[str], cwd: Path = REPO_ROOT) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        command,
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if result.returncode:
        raise RuntimeError(
            f"Command failed ({result.returncode}): {' '.join(command)}\n{result.stdout}\n{result.stderr}"
        )
    return result


PERMISSION_NAMES = frozenset({
    "external_submission",
    "background_monitor",
    "connector_changes",
    "browser_control",
    "dependency_install",
    "library_write",
})

REQUIRED_DEPLOYMENT_FILES = (
    "kimi/ENTRY.md",
    "kimi/project-AGENTS.template.md",
    "kimi/review_config.example.json",
    "kimi/review_progress.example.json",
    "survey-agent.md",
    "paper-agent.md",
    "shared/collaboration-protocol.md",
    "modules/00-init.md",
    "modules/04-pdf-download.md",
    "modules/09-literature-review.md",
    "modules/10-manuscript.md",
    "modules/11-rewrite.md",
    "modules/14-review.md",
    "modules/18-airaxiv-review.md",
    "modules/19-extension-interface.md",
    "docs/deployment/course-paper-retrospective.md",
    "docs/roadmap/integration-candidates.md",
    "scripts/literature_schema.py",
    "scripts/generate_bib.py",
    "scripts/render_citations.py",
    "examples/transformer-foundations-smoke-test/data/references-v2.json",
    "examples/transformer-foundations-smoke-test/evidence/evidence_records.json",
    "examples/transformer-foundations-smoke-test/source/09_literature_review_source.md",
)

# Required prose is scoped to a real Markdown section. HTML comments and fenced
# examples are ignored so a keyword-only shell cannot satisfy the contract.
WORKFLOW_REQUIREMENTS = {
    "shared/evidence-protocol.md": {
        "## 9. Key-Materials Gate": ["materials_manifest.json", "A waiver is not `verified`", "supplement"],
        "## 10. Review Sources and One-Shot External Authorizations": ["not evidence grades", "one-shot authorization", "consent precedes"],
    },
    "shared/collaboration-protocol.md": {
        "## 1. Canonical Records": ["local_initialized", "ai_disclosure_draft_revision", "idempotent"],
        "## 2. Synchronize After Every Substantive Change": ["preserve human changes", "Record what actually changed"],
        "## 3. Disclosure Is a Default Draft Section": ["after the References", "Explicitly remind the user"],
        "## 4. Lightweight Logs or Local Git for Large Projects": ["Do not run `git init`"],
        "## 5. Final Synchronization Gate": ["final artifact read-back"],
    },
    "modules/00-init.md": {
        "#### 2f. Key PDFs and Supplementary Materials (Explicit Request)": ["Please provide known seed papers", "materials_manifest.json"],
        "#### 2g. Disclosure, Review, and External-Release Choices": ["local_initialized", "fresh independent verification", "every actual submission/update"],
    },
    "modules/04-pdf-download.md": {
        "### Unified Material Intake": ["container_valid", "identity_verified", "text_readable", "pending_intake"],
        "### Quality Gates": ["regardless of source", "pending user decisions"],
    },
    "modules/11-rewrite.md": {
        "#### Step 1: Extract Draft Content Without Changing Revision State": ["never default to `--track-changes=accept`"],
        "#### Step 3: Normalize the Reference System": ["{REF:paper_id}", "Ambiguous mappings remain visible blockers"],
        "#### Step 5: Generate a Guarded, Versioned Document": ["reread and hash the current source"],
    },
    "modules/14-review.md": {
        "### Independent Post-Revision Verification": ["fresh subagent", "`fail`: return", "`degraded` or `degraded/unavailable`"],
        "### Quality Gates": ["returned `pass` for normal delivery"],
    },
    "modules/18-airaxiv-review.md": {
        "## 2. Initialization and Read-Only Probe": ["get_api_key_info", "current account usage"],
        "## 3. Mandatory Informed Consent Before Bytes Leave the Machine": ["create_upload", "cached, indexed", "another hash"],
        "## 4. Build a Separate Public-Release Copy": ["unconditionally", "hard block before `create_upload`"],
        "### Public Read-Back for Every New Submission and Update": ["first submission and every later version", "SHA-256", "Do not start default polling"],
    },
    "modules/19-extension-interface.md": {
        "## 3. Adapter Result": ["base_draft_revision", "base_draft_sha256", "reread and hash the current source", "quarantine the result"],
        "## 4. Permission Mapping": ["browser_control", "external_submission"],
    },
    "kimi/ENTRY.md": {
        "## 3. Permission and Safety Contract": ["standing permission never substitutes", "operation-specific informed consent"],
        "## 5. Evidence and Failure Rules": ["base_draft_sha256", "quarantine the result"],
        "## 6. Delivery Gate": ["result of `pass`", "visibly labeled evidence-limited"],
    },
    "kimi/project-AGENTS.template.md": {
        "## Delivery": ["status `pass`", "`fail` returns to repair", "user-approved, visibly labeled evidence-limited"],
    },
    "survey-agent.md": {
        "*": ["modules/14-review.md", "modules/18-airaxiv-review.md", "modules/19-extension-interface.md", "base_draft_sha256", "merge only the fields"],
    },
    "paper-agent.md": {
        "*": ["Existing-Draft Intake", "modules/14-review.md", "modules/18-airaxiv-review.md", "modules/19-extension-interface.md", "base_draft_sha256", "{REF:paper_id}", "publish, email, push"],
    },
}


def require_files(root: Path = REPO_ROOT) -> None:
    missing = [relative for relative in REQUIRED_DEPLOYMENT_FILES if not (root / relative).is_file()]
    if missing:
        raise RuntimeError(f"Deployment package is incomplete: {missing}")


def markdown_sections(text: str) -> dict[str, str]:
    """Return comment/fence-free prose by exact Markdown heading, plus '*'."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    cleaned: list[str] = []
    fence: str | None = None
    for line in text.splitlines():
        marker = re.match(r"^\s*(```|~~~)", line)
        if marker:
            token = marker.group(1)
            if fence is None:
                fence = token
            elif fence == token:
                fence = None
            continue
        if fence is None:
            cleaned.append(line)

    sections: dict[str, list[str]] = {}
    current = "*"
    for line in cleaned:
        heading = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line)
        if heading:
            current = f"{heading.group(1)} {heading.group(2)}"
            sections.setdefault(current, [])
        else:
            sections.setdefault(current, []).append(line)
    result = {heading: "\n".join(lines) for heading, lines in sections.items()}
    result["*"] = "\n".join(cleaned)
    return result


def workflow_contract_checks(root: Path = REPO_ROOT) -> list[str]:
    """Static semantic non-regression checks; no network or external service test."""
    config = json.loads((root / "kimi" / "review_config.example.json").read_text(encoding="utf-8"))
    permissions = config.get("permissions", {})
    if set(permissions) != PERMISSION_NAMES or not all(value is False for value in permissions.values()):
        raise RuntimeError("Exactly the six named permissions must exist and default to false")
    if config.get("capabilities", {}).get("airaxiv_mcp") is not False:
        raise RuntimeError("AiraXiv capability must default to unavailable/unprobed")

    progress = json.loads((root / "kimi" / "review_progress.example.json").read_text(encoding="utf-8"))
    required_progress_fields = {
        "draft_revision",
        "output_revision",
        "ai_disclosure_status",
        "ai_disclosure_draft_revision",
        "ai_disclosure_user_reminded_at",
        "review_rounds",
        "external_action_log",
        "independent_verification",
    }
    missing_progress = sorted(required_progress_fields - set(progress))
    if missing_progress:
        raise RuntimeError(f"Progress template is missing required fields: {missing_progress}")
    for field in ("review_rounds", "external_action_log"):
        if type(progress[field]) is not list or progress[field]:
            raise RuntimeError(f"{field} must initially be an empty list")
    for field in ("draft_revision", "output_revision", "ai_disclosure_draft_revision"):
        if type(progress.get(field)) is not int or progress[field] != 0:
            raise RuntimeError(f"{field} must initially be integer zero")
    if progress["ai_disclosure_status"] != "not_started" or progress["ai_disclosure_user_reminded_at"] is not None:
        raise RuntimeError("Disclosure example must start unset with no reminder timestamp")
    verification = progress["independent_verification"]
    if type(verification) is not dict:
        raise RuntimeError("independent_verification must be an object")
    required_verification_fields = {"status", "draft_sha256", "output_sha256"}
    missing_verification = sorted(required_verification_fields - set(verification))
    if missing_verification:
        raise RuntimeError(f"Independent verification is missing required fields: {missing_verification}")
    if verification["status"] != "not_started" or any(
        verification[field] is not None for field in ("draft_sha256", "output_sha256")
    ):
        raise RuntimeError("Independent verification must start unset with null hashes")

    missing = []
    for relative, sections_required in WORKFLOW_REQUIREMENTS.items():
        sections = markdown_sections((root / relative).read_text(encoding="utf-8"))
        for heading, phrases in sections_required.items():
            prose = sections.get(heading, "")
            missing.extend(f"{relative} / {heading}: {phrase}" for phrase in phrases if phrase not in prose)
    if missing:
        raise RuntimeError(f"Workflow contract is incomplete: {missing}")
    return sorted(WORKFLOW_REQUIREMENTS)


def offline_checks(output: Path, report: dict) -> None:
    if sys.version_info < (3, 10):
        raise RuntimeError(f"Python 3.10+ is required; current is {sys.version}")
    require_files()
    workflow_files = workflow_contract_checks()
    references_source = EXAMPLE_ROOT / "data" / "references-v2.json"
    references = json.loads(references_source.read_text(encoding="utf-8"))
    if len(references["papers"]) != 3:
        raise RuntimeError("Example corpus must contain exactly three papers")
    config = json.loads((REPO_ROOT / "kimi" / "review_config.example.json").read_text(encoding="utf-8"))
    if set(config["permissions"]) != PERMISSION_NAMES or not all(value is False for value in config["permissions"].values()):
        raise RuntimeError("Exactly the six named permissions must exist and default to false")

    bib = output / "references.bib"
    run([sys.executable, str(REPO_ROOT / "scripts" / "generate_bib.py"), "--input", str(references_source), "--output", str(bib)])
    if bib.read_text(encoding="utf-8").count("@misc") != 3:
        raise RuntimeError("Expected three BibTeX entries")

    rendered = output / "rendered.md"
    source = EXAMPLE_ROOT / "source" / "09_literature_review_source.md"
    run([
        sys.executable,
        str(REPO_ROOT / "scripts" / "render_citations.py"),
        "--references", str(references_source),
        "--input", str(source),
        "--output", str(rendered),
        "--format", "numeric",
    ])
    if "{REF:" in rendered.read_text(encoding="utf-8"):
        raise RuntimeError("Unresolved citation placeholder after rendering")

    invalid_source = output / "invalid.md"
    invalid_output = output / "invalid-rendered.md"
    invalid_source.write_text("Unknown {REF:p_9999}\n", encoding="utf-8")
    invalid = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "scripts" / "render_citations.py"),
            "--references", str(references_source),
            "--input", str(invalid_source),
            "--output", str(invalid_output),
            "--format", "numeric",
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if invalid.returncode == 0 or invalid_output.exists():
        raise RuntimeError("Unknown citation was accepted or produced partial output")

    tests = run([sys.executable, "-m", "unittest", "discover", "-s", "tests"])
    report["offline"] = {
        "result": "PASS",
        "python": sys.version.split()[0],
        "papers": 3,
        "bibtex_entries": 3,
        "citation_rendering": "PASS",
        "unknown_citation_blocked_without_partial_output": True,
        "unit_tests": tests.stdout.strip().splitlines()[-1] if tests.stdout.strip() else "PASS",
        "permissions_default_off": True,
        "workflow_contract": "PASS",
        "workflow_contract_scope": "static section-scoped Markdown and JSON defaults; comments/fences ignored; no external-service test",
        "workflow_contract_files": workflow_files,
        "airaxiv_network_test": "not_performed",
    }


def fetch(url: str, timeout: int = 60) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "AgentSurveyPipeline-DeploymentCheck/1.0"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def check_arxiv_identity(report: dict) -> None:
    root = ET.fromstring(fetch(ARXIV_API))
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    entries = root.findall("atom:entry", ns)
    expected = {
        "1706.03762": "Attention Is All You Need",
        "1810.04805": "BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding",
        "2005.14165": "Language Models are Few-Shot Learners",
    }
    found = {}
    for entry in entries:
        identifier = entry.findtext("atom:id", default="", namespaces=ns)
        title = " ".join(entry.findtext("atom:title", default="", namespaces=ns).split())
        for arxiv_id, expected_title in expected.items():
            if arxiv_id in identifier and title == expected_title:
                found[arxiv_id] = title
    if set(found) != set(expected):
        raise RuntimeError(f"arXiv identity binding incomplete: {found}")
    report["online_identity"] = {"result": "PASS", "verified": len(found), "source": ARXIV_API}


def online_checks(output: Path, report: dict) -> None:
    pdftotext = shutil.which("pdftotext")
    if not pdftotext:
        raise RuntimeError("Online evidence checks require pdftotext in PATH")
    check_arxiv_identity(report)
    pdf_dir = output / "_pdfs"
    manifest = output / "download_manifest.json"
    references_source = EXAMPLE_ROOT / "data" / "references-v2.json"
    download = run([
        sys.executable,
        str(REPO_ROOT / "scripts" / "download_pdfs.py"),
        "--input", str(references_source),
        "--output-dir", str(pdf_dir),
        "--manifest", str(manifest),
    ])
    manifest_data = json.loads(manifest.read_text(encoding="utf-8"))
    recovered = False
    for failure in manifest_data.get("failed_references", []):
        if failure["paper_id"] != "p_0002":
            raise RuntimeError(f"Unrecoverable download failure: {failure}")
        content = fetch("https://arxiv.org/pdf/1810.04805v2")
        target = pdf_dir / PDF_NAMES["p_0002"]
        target.write_bytes(content)
        recovered = True
    for paper_id, filename in PDF_NAMES.items():
        pdf = pdf_dir / filename
        if not pdf.is_file() or pdf.read_bytes()[:5] != b"%PDF-" or pdf.stat().st_size < 1024:
            raise RuntimeError(f"Missing or invalid PDF for {paper_id}: {pdf}")

    evidence = json.loads((EXAMPLE_ROOT / "evidence" / "evidence_records.json").read_text(encoding="utf-8"))
    evidence_dir = output / "_evidence" / "text"
    evidence_dir.mkdir(parents=True, exist_ok=True)
    evidence_results = []
    for record in evidence["records"]:
        paper_id = record["paper_id"]
        raw = evidence_dir / f"{paper_id}_page_001_raw.txt"
        layout = "raw" if paper_id == "p_0002" else "layout"
        run([pdftotext, "-enc", "UTF-8", "-f", "1", "-l", "1", f"-{layout}", str(pdf_dir / PDF_NAMES[paper_id]), str(raw)])
        normalized = re.sub(r"\s+", " ", raw.read_text(encoding="utf-8")).strip()
        normalized_path = evidence_dir / f"{paper_id}_page_001.txt"
        normalized_path.write_text(normalized + "\n", encoding="utf-8", newline="\n")
        if record["quote"] not in normalized:
            raise RuntimeError(f"Quote not found in downloaded full text: {record['evidence_id']}")
        evidence_results.append({"evidence_id": record["evidence_id"], "grade": "A", "quote_found": True})
    report["online"] = {
        "result": "PASS",
        "downloaded_pdfs": 3,
        "bert_versioned_url_recovery_used": recovered,
        "a_grade_evidence": evidence_results,
        "download_console": download.stdout.strip().splitlines()[-1] if download.stdout.strip() else "",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true", help="Also run arXiv download and full-text evidence checks")
    parser.add_argument("--output-dir", help="Report directory; default is a unique system-temp directory")
    args = parser.parse_args()
    output = Path(args.output_dir).resolve() if args.output_dir else Path(tempfile.mkdtemp(prefix="agent-survey-deployment-"))
    output.mkdir(parents=True, exist_ok=True)
    report = {
        "schema_version": "1.0",
        "repo_root": str(REPO_ROOT),
        "output_dir": str(output),
        "network_used": bool(args.online),
        "tools": {
            name: shutil.which(name)
            for name in ("pdftotext", "pdftoppm", "node", "npm", "pandoc", "soffice")
        },
    }
    try:
        offline_checks(output, report)
        if args.online:
            online_checks(output, report)
        report["result"] = "PASS"
    except Exception as exc:
        report["result"] = "ERROR"
        report["error"] = str(exc)
        write_json(output / "deployment-check.json", report)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        raise SystemExit(1) from exc
    write_json(output / "deployment-check.json", report)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
