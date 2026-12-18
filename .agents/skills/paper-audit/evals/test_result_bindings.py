"""Contract tests for reproducible manuscript scalars, including the real audit entry point."""
import contextlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import audit
import bind_result_values as bind
from prepare_review_workspace import prepare_workspace


class ResultBindingTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=os.getenv("AGENTHUB_TEST_ROOT"))
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name)
        self.paper = self.project / "paper"
        self.paper.mkdir()
        self.tables = self.project / "results/tables"
        self.tables.mkdir(parents=True)
        self.table = self.tables / "summary.csv"
        self.table.write_text("method,split,recall\nproposed,test,0.8755\nbase,test,0.81\n", encoding="utf-8")
        self.tex = self.paper / "main.tex"
        self.tex.write_text("\\documentclass{article}\n\\input{generated-values}\n\\begin{document}\n"
                            "\\input{results}\n\\end{document}\n", encoding="utf-8")
        self.child = self.paper / "results.tex"
        self.child.write_text("\\section{Results}\nRecall reached \\ResearchValueRecall{} on held-out devices.\n", encoding="utf-8")
        self.spec = {"manuscript": "main.tex", "values": {"Recall": {
            "table": "summary.csv", "where": {"method": "proposed", "split": "test"},
            "column": "recall", "display": "fraction-as-percent", "decimals": 1}}}
        self.save()
        self.out = self.paper / bind.OUTPUT

    def save(self):
        (self.paper / bind.SPEC).write_text(json.dumps(self.spec), encoding="utf-8")

    def run_cli(self, mode):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return bind.main([mode, "--project", str(self.project)])

    def test_write_check_and_review_read_the_same_value(self):
        self.assertEqual(self.run_cli("write"), 0)
        self.assertIn(r"{87.6\%}", self.out.read_text(encoding="utf-8"))
        old = self.out.stat().st_mtime_ns
        self.assertEqual(self.run_cli("write"), 0)
        self.assertEqual(self.out.stat().st_mtime_ns, old)
        self.assertEqual(self.run_cli("check"), 0)
        workspace = prepare_workspace(str(self.tex), str(self.project / "review"))
        body = (workspace / "sections/result.md").read_text(encoding="utf-8")
        self.assertIn("87.6", body)
        self.assertNotIn("ResearchValueRecall", body)

    def test_changed_source_blocks_gate_until_refreshed(self):
        self.assertEqual(self.run_cli("write"), 0)
        old = self.out.read_bytes()
        self.table.write_text(self.table.read_text().replace("0.8755", "0.895"), encoding="utf-8")
        self.assertEqual(self.run_cli("check"), 1)
        self.assertEqual(old, self.out.read_bytes())
        with contextlib.redirect_stdout(io.StringIO()):
            result = audit.run_audit(str(self.tex), mode="gate")
        self.assertTrue(any(i.module == "RESULT-BINDINGS" and i.severity == "Critical" for i in result.issues))
        self.assertEqual(self.run_cli("write"), 0)
        self.assertEqual(self.run_cli("check"), 0)

    def test_ambiguous_absent_and_nonfinite_cells_preserve_previous_output(self):
        self.assertEqual(self.run_cli("write"), 0)
        old = self.out.read_bytes()
        for data in ["proposed,test,0.5\nproposed,test,0.8", "other,test,0.8", "proposed,test,NaN",
                     "proposed,test,Infinity", "proposed,test,nonsense"]:
            with self.subTest(data=data):
                self.table.write_text("method,split,recall\n" + data, encoding="utf-8")
                self.assertEqual(self.run_cli("write"), 1)
                self.assertEqual(self.out.read_bytes(), old)

    def test_missing_input_undefined_and_comment_only_use_fail(self):
        self.assertEqual(self.run_cli("write"), 0)
        for content in [r"\ResearchValueMisspelled{}", r"% \ResearchValueRecall{}", r"\verb|\ResearchValueRecall|"]:
            with self.subTest(content=content):
                self.child.write_text(content, encoding="utf-8")
                self.assertEqual(self.run_cli("check"), 1)
        self.tex.write_text(r"\section{Results}Some text.", encoding="utf-8")
        self.assertEqual(self.run_cli("check"), 1)

    def test_duplicate_keys_invalid_scope_and_author_file_are_rejected(self):
        self.out.write_text("Author manuscript data.", encoding="utf-8")
        self.assertEqual(self.run_cli("write"), 1)
        self.assertEqual(self.out.read_text(), "Author manuscript data.")
        self.spec["values"]["Recall"]["table"] = "../../paper/main.tex"
        self.save()
        self.assertEqual(self.run_cli("write"), 1)
        (self.paper / bind.SPEC).write_text('{"manuscript":"main.tex","values":{},"values":{}}', encoding="utf-8")
        self.assertEqual(self.run_cli("write"), 1)

    def test_same_configuration_across_tables(self):
        self.table.write_text("method,split,recall,variant\nproposed,test,0.85,a\n", encoding="utf-8")
        other = self.tables / "external.csv"
        other.write_text("site,precision,variant\neast,0.92,a\n", encoding="utf-8")
        rule = {"table": other.name, "where": {"site": "east"}, "column": "precision",
                "display": "fraction-as-percent", "decimals": 1, "same_as": {"Recall": ["variant"]}}
        self.spec["values"]["Precision"] = rule
        self.save()
        self.assertEqual(self.run_cli("write"), 0)
        baseline = self.out.read_bytes()
        for variant in ("b", ""):
            other.write_text(f"site,precision,variant\neast,0.92,{variant}\n", encoding="utf-8")
            self.assertEqual(self.run_cli("write"), 1)
            self.assertEqual(self.run_cli("check"), 1)
            self.assertEqual(baseline, self.out.read_bytes())
        for peer in ({"Unknown": ["variant"]}, {"Recall": []}, {"Recall": ["missing"]}, {}):
            rule["same_as"] = peer
            self.save()
            self.assertEqual(self.run_cli("write"), 1)
        del rule["same_as"]
        self.save()
        self.assertEqual(self.run_cli("write"), 0)

    def test_decimal_rounding_does_not_infer_units(self):
        self.assertEqual(bind.render_value("1.025", "number", 2), "1.02")
        self.assertEqual(bind.render_value("-0.0001", "number", 2), "0.00")
        self.assertEqual(bind.render_value("0.05", "fraction-as-percent", 1), r"5.0\%")
