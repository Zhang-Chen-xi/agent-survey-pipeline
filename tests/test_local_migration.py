from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import download_pdfs  # noqa: E402
import verify_bib  # noqa: E402
from generate_bib import generate_entry, make_bibkey  # noqa: E402
from literature_schema import (  # noqa: E402
    LiteratureSchemaError,
    load_literature_data,
    normalize_literature_data,
    write_literature_data,
)
from render_citations import CitationRenderError, render_citations  # noqa: E402


def sample_paper(**overrides):
    paper = {
        "paper_id": "p_0001",
        "title": "Attention Is All You Need",
        "authors": ["Vaswani, Ashish"],
        "year": 2017,
        "venue": "NeurIPS",
        "type": "conference",
        "doi": None,
        "url": "https://arxiv.org/abs/1706.03762",
        "arxiv_id": "1706.03762",
    }
    paper.update(overrides)
    return paper


class LiteratureSchemaTests(unittest.TestCase):
    def test_v2_paper_is_preserved(self):
        data = normalize_literature_data({"schema_version": "2.0", "papers": [sample_paper()]})
        self.assertEqual(data["schema_version"], "2.0")
        self.assertEqual(len(data["papers"]), 1)
        self.assertEqual(data["papers"][0]["paper_id"], "p_0001")
        self.assertEqual(data["papers"][0]["verification_status"], "pending")

    def test_legacy_envelope_is_migrated(self):
        legacy = sample_paper()
        legacy["ref_id"] = 7
        del legacy["paper_id"]
        data = normalize_literature_data({"references": [legacy], "source_paper": "seed"})
        self.assertNotIn("references", data)
        self.assertEqual(data["papers"][0]["paper_id"], "p_0001")
        self.assertEqual(data["papers"][0]["legacy_ref_id"], 7)
        self.assertEqual(data["source_paper"], "seed")

    def test_legacy_top_level_list_is_supported(self):
        legacy = sample_paper()
        del legacy["paper_id"]
        data = normalize_literature_data([legacy])
        self.assertEqual(len(data["papers"]), 1)
        self.assertEqual(data["papers"][0]["paper_id"], "p_0001")

    def test_unknown_shape_fails_instead_of_returning_zero(self):
        with self.assertRaises(LiteratureSchemaError):
            normalize_literature_data({"schema_version": "2.0", "papers": {}})
        with self.assertRaises(LiteratureSchemaError):
            normalize_literature_data({"unexpected": []})

    def test_duplicate_paper_id_fails(self):
        with self.assertRaisesRegex(LiteratureSchemaError, "Duplicate paper_id"):
            normalize_literature_data({"papers": [sample_paper(), sample_paper()]})

    def test_pmid_is_never_promoted_to_pmcid(self):
        paper = sample_paper(enrichment={"pubmed_id": "123456"})
        data = normalize_literature_data({"papers": [paper]})
        self.assertEqual(data["papers"][0]["pmid"], "123456")
        self.assertIsNone(data["papers"][0]["pmcid"])

    def test_legacy_pmc_id_is_normalized_separately(self):
        paper = sample_paper(pmc_id="PMC123", enrichment={"pubmed_id": "123456"})
        data = normalize_literature_data({"papers": [paper]})
        self.assertEqual(data["papers"][0]["pmid"], "123456")
        self.assertEqual(data["papers"][0]["pmcid"], "PMC123")

    def test_write_refuses_overwrite_by_default(self):
        data = normalize_literature_data({"papers": [sample_paper()]})
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "references.json"
            write_literature_data(output, data)
            with self.assertRaises(FileExistsError):
                write_literature_data(output, data)


class HelperScriptTests(unittest.TestCase):
    def test_generate_bib_cli_accepts_v2_and_legacy(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            v2_paper = sample_paper()
            legacy_paper = sample_paper()
            legacy_paper["ref_id"] = 1
            del legacy_paper["paper_id"]
            inputs = {
                "v2": {"schema_version": "2.0", "papers": [v2_paper]},
                "legacy": {"references": [legacy_paper]},
            }
            for name, payload in inputs.items():
                with self.subTest(name=name):
                    source = tmp_path / f"{name}.json"
                    output = tmp_path / f"{name}.bib"
                    source.write_text(json.dumps(payload), encoding="utf-8")
                    result = subprocess.run(
                        [
                            sys.executable,
                            str(SCRIPTS / "generate_bib.py"),
                            "--input",
                            str(source),
                            "--output",
                            str(output),
                        ],
                        cwd=ROOT,
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                        check=False,
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn("Loaded 1 references", result.stdout)
                    self.assertIn("p_0001", result.stdout)
                    self.assertIn("@inproceedings", output.read_text(encoding="utf-8"))

    def test_explicit_bibkey_and_existing_page_range_are_preserved(self):
        paper = sample_paper(bibkey="Vaswani2017Attention", pages="123--145")
        key = make_bibkey(paper, set())
        self.assertEqual(key, "vaswani2017attention")
        entry = generate_entry(paper, key)
        self.assertIn("pages     = {123--145}", entry)
        self.assertNotIn("123----145", entry)

    def test_downloader_uses_pmcid_not_pmid(self):
        paper = sample_paper(
            arxiv_id=None,
            pmcid="PMC123",
            enrichment={"pubmed_id": "999999"},
        )
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(
            download_pdfs, "try_arxiv", return_value=False
        ), mock.patch.object(
            download_pdfs, "try_pmc", return_value=True
        ) as pmc_mock, mock.patch.object(download_pdfs.time, "sleep"):
            result = download_pdfs.download_reference(paper, tmp)
        self.assertTrue(result["success"])
        self.assertEqual(result["paper_id"], "p_0001")
        self.assertEqual(pmc_mock.call_args.args[0], "PMC123")
        self.assertNotEqual(pmc_mock.call_args.args[0], "999999")

    def test_unverified_network_failure_is_not_called_fabrication(self):
        entry = {"bibkey": "unknown2026paper", "title": "Unknown Paper", "doi": "10.1234/example"}
        with mock.patch.object(verify_bib, "crossref_verify", return_value={"error": "timeout"}), mock.patch.object(
            verify_bib, "crossref_search_title", return_value={"error": "timeout"}
        ), mock.patch.object(
            verify_bib, "semantic_scholar_verify", return_value={"error": "rate limited"}
        ), mock.patch.object(verify_bib.time, "sleep"):
            result = verify_bib.verify_entry(entry)
        self.assertEqual(result["status"], "UNVERIFIED")
        self.assertIsNone(result["hallucination_type"])
        self.assertIn("review_note", result["details"])


    def test_crossref_candidate_requires_author_and_year_binding(self):
        entry = {
            "bibkey": "brown2020language",
            "title": "Language Models are Few-Shot Learners",
            "author": "Brown, Tom B. and Mann, Benjamin",
            "year": "2020",
        }
        wrong_candidate = {
            "DOI": "10.65525/svup.9788199778009.2026.224-230",
            "title": ["Language Models are Few-Shot Learners"],
            "author": [{"given": "Sourav", "family": "Malakar"}],
            "published": {"date-parts": [[2026]]},
        }
        with mock.patch.object(verify_bib, "crossref_search_title", return_value=wrong_candidate), mock.patch.object(
            verify_bib, "semantic_scholar_verify", return_value=None
        ), mock.patch.object(verify_bib.time, "sleep"):
            result = verify_bib.verify_entry(entry)
        self.assertEqual(result["status"], "UNVERIFIED")
        self.assertNotIn("found_doi", result["details"])
        self.assertEqual(
            result["details"]["crossref_candidate_rejected"]["doi"],
            "10.65525/svup.9788199778009.2026.224-230",
        )

    def test_crossref_candidate_with_valid_binding_is_accepted(self):
        entry = {
            "bibkey": "devlin2018bert",
            "title": "BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding",
            "author": "Devlin, Jacob and Chang, Ming-Wei",
            "year": "2018",
        }
        valid_candidate = {
            "DOI": "10.18653/v1/N19-1423",
            "title": ["BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding"],
            "author": [{"given": "Jacob", "family": "Devlin"}],
            "published-print": {"date-parts": [[2019]]},
        }
        with mock.patch.object(verify_bib, "crossref_search_title", return_value=valid_candidate), mock.patch.object(
            verify_bib, "semantic_scholar_verify", return_value=None
        ), mock.patch.object(verify_bib.time, "sleep"):
            result = verify_bib.verify_entry(entry)
        self.assertEqual(result["status"], "VERIFIED")
        self.assertEqual(result["details"]["found_doi"], "10.18653/v1/N19-1423")
        self.assertTrue(result["details"]["identifier_binding"]["author_match"])
        self.assertTrue(result["details"]["identifier_binding"]["year_match"])


class CitationRenderingTests(unittest.TestCase):
    def test_numeric_and_latex_rendering(self):
        papers = [sample_paper(), sample_paper(paper_id="p_0002", title="Second Paper", bibkey="second2017paper")]
        numeric = render_citations("First {REF:p_0001}; second {REF:p_0002}.", papers, "numeric")
        latex = render_citations("First {REF:p_0001}; second {REF:p_0002}.", papers, "latex")
        self.assertEqual(numeric, "First [1]; second [2].")
        self.assertIn("\\cite{vaswani2017attention}", latex)
        self.assertIn("\\cite{second2017paper}", latex)

    def test_unknown_id_fails_instead_of_being_dropped(self):
        with self.assertRaisesRegex(CitationRenderError, "p_9999"):
            render_citations("Bad citation {REF:p_9999}", [sample_paper()])

    def test_cli_does_not_create_partial_output_on_unknown_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            references = tmp_path / "references.json"
            source = tmp_path / "draft.md"
            output = tmp_path / "rendered.md"
            references.write_text(
                json.dumps(normalize_literature_data({"papers": [sample_paper()]})),
                encoding="utf-8",
            )
            source.write_text("Unknown {REF:p_9999}", encoding="utf-8")
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS / "render_citations.py"),
                    "--references",
                    str(references),
                    "--input",
                    str(source),
                    "--output",
                    str(output),
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(output.exists())


class LocalTemplateTests(unittest.TestCase):
    def test_all_permissions_default_off(self):
        config = json.loads((ROOT / "kimi" / "review_config.example.json").read_text(encoding="utf-8"))
        self.assertEqual(len(config["permissions"]), 6)
        self.assertTrue(all(value is False for value in config["permissions"].values()))

    def test_progress_template_preserves_pending_decisions(self):
        progress = json.loads((ROOT / "kimi" / "review_progress.example.json").read_text(encoding="utf-8"))
        self.assertIn("run_id", progress)
        self.assertIn("input_revision", progress)
        self.assertTrue(progress["pending_user_decisions"])

    def test_local_entry_names_only_canonical_files(self):
        entry = (ROOT / "kimi" / "ENTRY.md").read_text(encoding="utf-8")
        self.assertIn("review_config.json", entry)
        self.assertIn("review_progress.json", entry)
        self.assertIn("{REF:paper_id}", entry)


if __name__ == "__main__":
    unittest.main()
