"""Regression checks for the opt-in paper-audit revision helpers."""
import os
from pathlib import Path
import sys
import tempfile
import unittest

try:
    import fitz
except ImportError:
    fitz = None

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / ".agents/skills/paper-audit/scripts"))
import revision


class RevisionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(temp.name)
        self.paper = Path("paper")
        self.paper.mkdir()

    def test_engine_log_boundaries(self):
        log = self.paper / "main.log"
        header = "This is XeTeX, Version 3.14\n"
        output = "Output written on main.pdf (2 pages).\n"
        warning = "LaTeX Warning: Citation 'key' on page 1 undefined on input line 3.\n"
        log.write_text(header + output, encoding="utf8")
        self.assertEqual(revision.tex_log(log)["findings"], [])
        for invalid in ("", header + warning, header + warning + output + header + output):
            log.write_text(invalid, encoding="utf8")
            with self.assertRaises(ValueError):
                revision.tex_log(log)

    def test_engine_log_reports_persistent_diagnostics(self):
        log = self.paper / "main.log"
        log.write_text("This is LuaHBTeX, Version 1.17\n"
                       "LaTeX Warning: There were undefined references.\n"
                       "warning (pdf backend): ignoring duplicate destination with the name 'page.1'\n"
                       "Missing character: There is no x in font.\n"
                       "LaTeX Warning: Label(s) may have changed. Rerun to get cross-references right.\n"
                       "Output written on main.pdf (1 page).\n", encoding="utf8")
        self.assertEqual([(f["kind"], f["line"]) for f in revision.tex_log(log)["findings"]],
                         [("unresolved", 2), ("duplicate", 3), ("glyph", 4), ("rerun", 5)])

    def test_stage_and_characters(self):
        original = self.paper / "draft.md"
        original.write_text("α and μm and ΔT", encoding="utf8")
        self.assertFalse(any(revision.language(original).values()))
        copy = Path(revision.workspace()["copy"]) / original
        copy.write_text("mеtric\u200b", encoding="utf8")  # Cyrillic e and zero-width space
        self.assertEqual(len(revision.language(copy)["character_candidates"]), 2)
        self.assertFalse(any(revision.language(original).values()))

    def test_equivalent_project_root_spelling(self):
        from unittest.mock import patch
        root = Path.cwd().resolve()
        alias = root / "paper" / ".."
        with patch.object(Path, "cwd", return_value=alias):
            copy = Path(revision.workspace()["copy"])
        self.assertTrue(copy.resolve().is_relative_to(root / "tmp"))
        self.assertTrue((copy / "paper").is_dir())

    def test_changed_citation_context(self):
        for name, value in (("v1", 3), ("v2", 4)):
            d = Path(name)
            d.mkdir()
            (d / "main.tex").write_text(r"\input{claims}")
            (d / "claims.tex").write_text(str(value) + r" tests \cite{sample}")
        result = revision.source_diff(Path("v1/main.tex"), Path("v2/main.tex"), ["main.tex"])
        self.assertEqual(result["review_citations"], ["sample"])
        self.assertEqual(result["outside_scope"], ["claims.tex"])

    @unittest.skipUnless(fitz, "Needs PyMuPDF")
    def test_wrapped_quote_and_section_number(self):
        notes, reply = Path("notes.md"), Path("reply.md")
        notes.write_text("## R1-C1\nReview the statement.")
        reply.write_text("## R1-C1\n改在第3节。\n**Revised:** This is the\nupdated text.\nPage 1",
                         encoding="utf8")
        with fitz.open() as doc:
            doc.new_page().insert_text((25, 50), "This is the updated text.")
            doc.save("main.pdf")
        item = revision.replies("main.pdf", reply, notes)["R1-C1"]
        self.assertEqual(item, {"excerpt_pages": [[1]], "review": []})
        reply.write_text("## R1-C1\n见第3页。\nRevised: This is the updated text.", encoding="utf8")
        self.assertIn("check page references", revision.replies("main.pdf", reply, notes)["R1-C1"]["review"])

    @unittest.skipUnless(fitz, "Needs PyMuPDF")
    def test_reply_evidence_and_ambiguity(self):
        notes = self.paper / "review_notes.md"
        response = self.paper / "reply.md"
        notes.write_text("## R2-C1\nClarify proof.\nExperiment: EXP2\nEvidence: missing.pdf")
        registry = Path("experiments/registry")
        registry.mkdir(parents=True)
        (registry / "experiments.csv").write_text("experiment_id,status\nEXP2,FAILED\n")
        response.write_text("## R2-C1\nSee page 5.\nRevised: Corrected statement.")
        with fitz.open() as doc:
            for _ in range(2):
                doc.new_page().insert_text((20, 40), "Corrected statement.")
            doc.save("new.pdf")
        original = Path("new.pdf").read_bytes()
        result = revision.replies("new.pdf", response, notes)["R2-C1"]
        self.assertEqual(result["excerpt_pages"], [[1, 2]])
        self.assertEqual(len(result["review"]), 4)
        self.assertEqual(original, Path("new.pdf").read_bytes())
