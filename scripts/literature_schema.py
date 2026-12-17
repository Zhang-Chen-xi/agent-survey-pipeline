#!/usr/bin/env python3
"""Canonical v2 literature-record loading and legacy migration.

The v2 envelope uses ``papers`` and stable ``paper_id`` keys. Legacy lists and
``references`` envelopes are normalized explicitly; unknown shapes raise an
error instead of being silently interpreted as an empty corpus.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "2.0"


class LiteratureSchemaError(ValueError):
    """Raised when literature data cannot be normalized without data loss."""


def _string_list(value: Any, field: str, index: int) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise LiteratureSchemaError(f"papers[{index}].{field} must be a string list")
    return list(value)


def _normalize_identifiers(paper: dict[str, Any]) -> None:
    enrichment = paper.get("enrichment")
    if not isinstance(enrichment, dict):
        enrichment = {}

    if not paper.get("pmid") and enrichment.get("pubmed_id"):
        paper["pmid"] = str(enrichment["pubmed_id"])

    # PMID and PMCID are different namespaces. Never promote pubmed_id to PMCID.
    pmcid = paper.get("pmcid") or paper.get("pmc_id")
    if pmcid:
        paper["pmcid"] = str(pmcid)
    paper.pop("pmc_id", None)


def normalize_literature_data(data: Any) -> dict[str, Any]:
    """Return a deep-copied, normalized v2 envelope.

    Accepted inputs:
    - v2 object with a ``papers`` list;
    - legacy object with a ``references`` list;
    - legacy top-level list of reference objects.
    """
    if isinstance(data, list):
        envelope: dict[str, Any] = {}
        papers = data
    elif isinstance(data, dict) and isinstance(data.get("papers"), list):
        envelope = copy.deepcopy(data)
        papers = envelope["papers"]
    elif isinstance(data, dict) and isinstance(data.get("references"), list):
        envelope = copy.deepcopy(data)
        papers = envelope.pop("references")
    else:
        raise LiteratureSchemaError(
            "Expected a v2 'papers' list, a legacy 'references' list, or a top-level list"
        )

    normalized_papers: list[dict[str, Any]] = []
    used_ids: set[str] = set()

    # Preserve every explicit paper_id before allocating IDs to legacy records.
    for index, raw_paper in enumerate(papers):
        if not isinstance(raw_paper, dict):
            raise LiteratureSchemaError(f"papers[{index}] must be an object")
        paper = copy.deepcopy(raw_paper)
        explicit_id = paper.get("paper_id")
        if explicit_id is not None:
            explicit_id = str(explicit_id).strip()
            if not explicit_id:
                raise LiteratureSchemaError(f"papers[{index}].paper_id cannot be empty")
            if explicit_id in used_ids:
                raise LiteratureSchemaError(f"Duplicate paper_id: {explicit_id}")
            used_ids.add(explicit_id)
            paper["paper_id"] = explicit_id
        normalized_papers.append(paper)

    next_id = 1
    for index, paper in enumerate(normalized_papers):
        legacy_id = paper.pop("ref_id", None)
        if "paper_id" not in paper:
            while f"p_{next_id:04d}" in used_ids:
                next_id += 1
            paper["paper_id"] = f"p_{next_id:04d}"
            used_ids.add(paper["paper_id"])
            next_id += 1
        if legacy_id is not None:
            paper["legacy_ref_id"] = legacy_id

        if not isinstance(paper.get("title"), str) or not paper["title"].strip():
            raise LiteratureSchemaError(f"papers[{index}].title is required")
        paper["authors"] = _string_list(paper.get("authors"), "authors", index)
        paper["sources"] = _string_list(paper.get("sources"), "sources", index)
        paper["tags"] = _string_list(paper.get("tags"), "tags", index)
        paper.setdefault("verification_status", "pending")
        paper.setdefault("fulltext_status", "none")
        paper.setdefault("fulltext_path", None)
        paper.setdefault("notes", "")
        for identifier in ("doi", "pmid", "pmcid", "arxiv_id"):
            paper.setdefault(identifier, None)
        _normalize_identifiers(paper)

    envelope["schema_version"] = SCHEMA_VERSION
    envelope["papers"] = normalized_papers
    envelope.setdefault("search_queries_used", [])
    envelope.setdefault("degradation_log", [])
    if not isinstance(envelope["search_queries_used"], list):
        raise LiteratureSchemaError("search_queries_used must be a list")
    if not isinstance(envelope["degradation_log"], list):
        raise LiteratureSchemaError("degradation_log must be a list")
    return envelope


def load_literature_data(path: str | Path) -> dict[str, Any]:
    """Load UTF-8 JSON and normalize it to the v2 envelope."""
    source = Path(path)
    try:
        with source.open("r", encoding="utf-8-sig") as handle:
            data = json.load(handle)
    except (OSError, json.JSONDecodeError) as exc:
        raise LiteratureSchemaError(f"Cannot read literature JSON {source}: {exc}") from exc
    return normalize_literature_data(data)


def write_literature_data(
    path: str | Path, data: dict[str, Any], *, overwrite: bool = False
) -> None:
    """Write normalized v2 JSON without overwriting existing data by default."""
    destination = Path(path)
    if destination.exists() and not overwrite:
        raise FileExistsError(f"Refusing to overwrite existing file: {destination}")
    normalized = normalize_literature_data(data)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(normalized, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
