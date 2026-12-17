#!/usr/bin/env python3
"""Render canonical {REF:paper_id} placeholders without dropping unknown IDs.

Examples:
    python render_citations.py --references references-v2.json --input draft.md \
        --output draft-numbered.md --format numeric
    python render_citations.py --references references-v2.json --input draft.md \
        --output draft-latex.md --format latex
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from generate_bib import make_bibkey
from literature_schema import load_literature_data

CITATION_PATTERN = re.compile(r"\{REF:([^{}\s]+)\}")


class CitationRenderError(ValueError):
    """Raised when a manuscript cannot be rendered losslessly."""


def _key_map(papers: list[dict]) -> dict[str, str]:
    existing_keys: set[str] = set()
    mapping: dict[str, str] = {}
    for paper in papers:
        key = make_bibkey(paper, existing_keys)
        existing_keys.add(key)
        mapping[paper["paper_id"]] = key
    return mapping


def render_citations(text: str, papers: list[dict], output_format: str = "numeric") -> str:
    """Render all canonical placeholders or raise before returning partial text."""
    paper_ids = {paper["paper_id"] for paper in papers}
    requested_ids = set(CITATION_PATTERN.findall(text))
    unknown = sorted(requested_ids - paper_ids)
    if unknown:
        raise CitationRenderError(f"Unknown paper_id citations: {', '.join(unknown)}")

    keys = _key_map(papers)
    numbers = {paper["paper_id"]: index for index, paper in enumerate(papers, start=1)}

    def replace(match: re.Match[str]) -> str:
        paper_id = match.group(1)
        if output_format == "numeric":
            return f"[{numbers[paper_id]}]"
        if output_format == "latex":
            return f"\\cite{{{keys[paper_id]}}}"
        if output_format == "bibkey":
            return keys[paper_id]
        raise CitationRenderError(f"Unsupported output format: {output_format}")

    rendered = CITATION_PATTERN.sub(replace, text)
    if CITATION_PATTERN.search(rendered):
        raise CitationRenderError("Unrendered citation placeholders remain")
    return rendered


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--references", required=True, help="Canonical v2 literature JSON")
    parser.add_argument("--input", "-i", required=True, help="Source Markdown/text")
    parser.add_argument("--output", "-o", required=True, help="Rendered output")
    parser.add_argument("--format", choices=("numeric", "latex", "bibkey"), default="numeric")
    parser.add_argument("--force", action="store_true", help="Explicitly replace existing output")
    args = parser.parse_args()

    destination = Path(args.output)
    if destination.exists() and not args.force:
        raise CitationRenderError(f"Refusing to overwrite existing file: {destination}")
    data = load_literature_data(args.references)
    source = Path(args.input).read_text(encoding="utf-8-sig")
    rendered = render_citations(source, data["papers"], args.format)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(rendered, encoding="utf-8", newline="\n")
    print(f"Rendered {len(set(CITATION_PATTERN.findall(source)))} unique paper_id citations")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        raise SystemExit(f"Citation rendering failed: {exc}") from exc
