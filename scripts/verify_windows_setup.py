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


def require_files() -> None:
    required = [
        "kimi/ENTRY.md",
        "scripts/literature_schema.py",
        "scripts/generate_bib.py",
        "scripts/render_citations.py",
        "examples/transformer-foundations-smoke-test/data/references-v2.json",
        "examples/transformer-foundations-smoke-test/evidence/evidence_records.json",
        "examples/transformer-foundations-smoke-test/source/09_literature_review_source.md",
    ]
    missing = [relative for relative in required if not (REPO_ROOT / relative).is_file()]
    if missing:
        raise RuntimeError(f"Deployment package is incomplete: {missing}")


def offline_checks(output: Path, report: dict) -> None:
    if sys.version_info < (3, 10):
        raise RuntimeError(f"Python 3.10+ is required; current is {sys.version}")
    require_files()
    references_source = EXAMPLE_ROOT / "data" / "references-v2.json"
    references = json.loads(references_source.read_text(encoding="utf-8"))
    if len(references["papers"]) != 3:
        raise RuntimeError("Example corpus must contain exactly three papers")
    config = json.loads((REPO_ROOT / "kimi" / "review_config.example.json").read_text(encoding="utf-8"))
    if not all(value is False for value in config["permissions"].values()):
        raise RuntimeError("Example permissions must all default to false")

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
