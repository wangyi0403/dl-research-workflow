"""Regression tests for audit evidence boundaries and real checker integration."""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import sys
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import audit
from check_bibliography import check_bibliography
from check_protocol import output_status, parse_script_output
from prepare_review_workspace import prepare_workspace
from report_generator import AuditResult, ChecklistItem, audit_exit_code, render_json_report


class AuditRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="agenthub-audit-", dir=os.environ.get("AGENTHUB_TEST_ROOT"))
        self.root = Path(self.temporary.name).resolve()

    def tearDown(self):
        self.temporary.cleanup()

    def document(self, name="main.tex"):
        source = self.root / name
        source.write_text(r"""\documentclass{article}
\title{Audit fixture}
\begin{document}
\begin{abstract}A local test of evidence handling.\end{abstract}
\section{Introduction}Software identity is documented \cite{a,b}.
\section{Methods}We preserve independent experimental units.
\section{Results}The recorded outcome is limited to the fixture.
\section{Limitations and disclosure}No population inference is made.
\section{Conclusion}The result is a bounded software test.
\bibliography{one,two}
\end{document}
""", encoding="utf-8")
        for key, filename in [("a", "one"), ("b", "two")]:
            (self.root / (filename + ".bib")).write_text(
                "@article{" + key + ", author={Example, A}, title={Fixture}, journal={Test}, year={2020}}",
                encoding="utf-8",
            )
        return source

    def test_clean_messages_are_not_findings(self):
        for text in ["PASS\nTotal entries: 1", "% GRAMMAR: No rule-based issues detected in selected scope.",
                     "[OK] Line 4: figure.pdf\nAll figures passed check.", "No citation stacking issues found."]:
            self.assertEqual(parse_script_output("test", text), [])

    def test_cli_json_stdout_is_machine_readable(self):
        source = self.document()
        completed = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "audit.py"), str(source), "--format", "json"],
            capture_output=True, text=True, encoding="utf-8", cwd=self.root,
        )
        self.assertIn(completed.returncode, (0, 2), completed.stderr)
        payload = json.loads(completed.stdout)
        if completed.returncode == 2:
            self.assertTrue(any(item["status"] in {"error", "skipped"} for item in payload["check_runs"]))
        self.assertEqual(payload["mode"], "quick-audit")
        self.assertIn("[audit]", completed.stderr)

    def test_cli_json_file_does_not_emit_non_json_stdout(self):
        source = self.document()
        report = self.root / "audit.json"
        completed = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "audit.py"), str(source), "--format", "json", "--output", str(report)],
            capture_output=True, text=True, encoding="utf-8", cwd=self.root,
        )
        self.assertIn(completed.returncode, (0, 2), completed.stderr)
        self.assertEqual(completed.stdout, "")
        payload = json.loads(report.read_text(encoding="utf-8"))
        self.assertEqual(payload["mode"], "quick-audit")
        if completed.returncode == 2:
            self.assertTrue(any(item["status"] in {"error", "skipped"} for item in payload["check_runs"]))

    def test_polish_precheck_does_not_write_state_files(self):
        source = self.document()
        before = sorted(self.root.rglob("*"))
        completed = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "audit.py"), str(source),
             "--mode", "polish", "--skip-logic", "--format", "json"],
            capture_output=True, text=True, encoding="utf-8", cwd=self.root,
        )
        payload = json.loads(completed.stdout)
        self.assertEqual(payload["mode"], "polish")
        self.assertEqual([check["check"] for check in payload["check_runs"]], ["sentences"])
        self.assertEqual(sorted(self.root.rglob("*")), before)

    def test_audit_report_protects_input_manuscript_and_previous_report(self):
        source = self.document()
        prior = self.root / "prior.json"
        prior.write_text('{"note":"keep original"}', encoding="utf-8")
        cases = [(source, []), (prior, ["--mode", "re-audit", "--previous-report", str(prior)])]
        for target, flags in cases:
            with self.subTest(target=target):
                original = target.read_bytes()
                result = subprocess.run(
                    [sys.executable, "-B", str(SCRIPTS / "audit.py"), str(source),
                     *flags, "--output", str(target)],
                    capture_output=True, text=True, encoding="utf-8", cwd=self.root,
                )
                self.assertEqual(result.returncode, 2)
                self.assertIn("conflicts with an input file", result.stderr)
                self.assertEqual(target.read_bytes(), original)

    def test_structured_details_stay_in_one_finding(self):
        result = parse_script_output("logic", "% LOGIC (Line 12) [Severity: Major] [Priority: P1]: Unsupported statement\n% Original: x = 0.1\n% Suggested: Check source\n% Rationale: Evidence mismatch")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].line, 12)
        self.assertEqual(result[0].original, "x = 0.1")
        self.assertEqual(result[0].rationale, "Evidence mismatch")

    def test_failed_process_is_not_clean(self):
        script = self.root / "crash.py"
        script.write_text("import sys\nprint('failure',file=sys.stderr)\nsys.exit(3)\n", encoding="utf-8")
        code, stdout, stderr = audit._run_check_script(script, "unused")
        self.assertEqual(output_status(stdout, code, stderr, []), "error")
        result = AuditResult("fixture.tex", "en", "gate", check_runs=[{"check": "format", "status": "error"}])
        self.assertEqual(audit_exit_code(result), 2)

    def test_gate_json_and_exit_agree(self):
        result = AuditResult("fixture.tex", "en", "gate", checklist=[ChecklistItem("Reference resolves", False)])
        self.assertEqual(audit_exit_code(result), 1)
        self.assertEqual(json.loads(render_json_report(result))["verdict"], "FAIL")

    def test_reference_json_array_retains_blocker(self):
        source = self.root / "broken.tex"
        source.write_text(r"\section{Results}See \ref{missing}.", encoding="utf-8")
        code, stdout, stderr = audit._run_check_script(SCRIPTS / "check_references.py", str(source), ["--json"])
        findings = parse_script_output("references", stdout)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].severity, "Critical")
        self.assertEqual(output_status(stdout, code, stderr, findings), "findings")

    def test_split_manuscript_reviews_included_text_and_original_reference_lines(self):
        source = self.root / "main.tex"
        sections = self.root / "sections"
        sections.mkdir()
        child = sections / "results.tex"
        source.write_text("\\section{Introduction}\nSee Figure~\\ref{fig:curve}.\n"
                          "% \\input{unused}\n\\input\n{sections/results}\n", encoding="utf-8")
        child.write_text("\\section{Results}\nHeld-out accuracy reached 82 percent.\n"
                         "\\label{fig:curve}\nSee Table~\\ref{tab:missing}.\n", encoding="utf-8")
        workspace = prepare_workspace(str(source), str(self.root / "review"))
        self.assertIn("Held-out accuracy", (workspace / "full_text.md").read_text(encoding="utf-8"))
        index = json.loads((workspace / "section_index.json").read_text(encoding="utf-8"))
        section = next(item for item in index if item["section_key"] == "result")
        self.assertIn(str(child), [span["file"] for span in section["source_spans"]])
        code, stdout, _ = audit._run_check_script(SCRIPTS / "check_references.py", str(source), ["--json"])
        findings = json.loads(stdout)
        self.assertEqual(code, 1)
        self.assertEqual(len(findings), 1)
        self.assertEqual((findings[0]["file"], findings[0]["line"]), (str(child), 4))
        self.assertIn("tab:missing", findings[0]["message"])
        original = child.read_bytes()
        output = subprocess.run([sys.executable, "-B", str(SCRIPTS / "audit.py"), str(source),
                                 "--output", str(child)], capture_output=True, text=True)
        self.assertNotEqual(output.returncode, 0)
        self.assertEqual(child.read_bytes(), original)

    def test_nested_includes_cycles_and_missing_files(self):
        from tex_sources import TexSources
        source = self.root / "main.tex"
        appendix = self.root / "appendix.tex"
        other = self.root / "other.tex"
        source.write_text("\\include{appendix}\n\\input{other}\n", encoding="utf-8")
        appendix.write_text("\\input{other}\n", encoding="utf-8")
        other.write_text("Measured outcome.\n", encoding="utf-8")
        tex = TexSources(source)
        tex.require_complete()
        self.assertEqual(tex.text.count("Measured outcome."), 2)
        other.write_text("\\input{main}\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Circular"):
            prepare_workspace(str(source), str(self.root / "review"))
        other.unlink()
        with self.assertRaisesRegex(ValueError, "not found"):
            prepare_workspace(str(source), str(self.root / "review"))

    def test_bibliography_uses_all_referenced_files(self):
        source = self.document()
        result = check_bibliography(source)
        self.assertEqual(result["total_entries"], 2)
        self.assertEqual(result["status"], "PASS")
        source.write_text(source.read_text().replace(r"\cite{a,b}", r"\cite{a,b,missing}"), encoding="utf-8")
        result = check_bibliography(source)
        self.assertEqual(result["status"], "FAIL")
        self.assertTrue(any("missing" in i["message"] for i in result["issues"]))

    def test_online_unavailable_keeps_json_and_local_blockers(self):
        from unittest.mock import patch
        source = self.document()
        with patch.dict(sys.modules, {"online_bib_verify": None}), contextlib.redirect_stdout(io.StringIO()) as out:
            result = check_bibliography(source, online=True)
            self.assertEqual(out.getvalue(), "")
            self.assertEqual(result["status"], "UNAVAILABLE")
            self.assertEqual(result["local_status"], "PASS")
            self.assertEqual(result["total_entries"], 2)
            (self.root / "two.bib").unlink()
            broken = check_bibliography(source, online=True)
        self.assertEqual(broken["status"], "FAIL")
        self.assertEqual(broken["online_status"], "UNAVAILABLE")
        self.assertTrue(any("two.bib" in i["message"] for i in broken["issues"]))

    def test_online_gate_cannot_pass_when_helper_is_unavailable(self):
        source = self.document()
        # Never contact a service, even on a machine with an optional helper.
        (self.root / "online_bib_verify.py").write_text("raise ImportError('offline fixture')", encoding="utf-8")
        completed = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "audit.py"), str(source),
             "--mode", "gate", "--online", "--format", "json"],
            cwd=self.root, capture_output=True, text=True, encoding="utf-8",
            env={**os.environ, "PYTHONPATH": str(self.root)},
        )
        self.assertEqual(completed.returncode, 2, completed.stderr)
        report = json.loads(completed.stdout)
        self.assertEqual(report["verdict"], "UNKNOWN")
        check = next(run for run in report["check_runs"] if run["check"] == "bib")
        self.assertEqual(check["status"], "skipped")
        self.assertIn("online_bib_verify", check["detail"])

    def test_online_lookup_is_bounded_and_inconclusive_matches_are_reported(self):
        from unittest.mock import Mock, patch
        source = self.document()
        module = Mock()
        lookup = module.OnlineBibVerifier.return_value.verify_entry
        lookup.return_value.status = "unverifiable"
        with patch.dict(sys.modules, {"online_bib_verify": module}):
            result = check_bibliography(source, online=True)
            self.assertEqual(result["status"], "UNAVAILABLE")
            self.assertIn("a, b", result["message"])
            lookup.return_value.status = "verified"
            lookup.return_value.suggested_doi = ""
            self.assertEqual(check_bibliography(source, online=True)["status"], "PASS")
            lookup.reset_mock()
            for filename in ("one.bib", "two.bib"):
                path = self.root / filename
                path.write_text(path.read_text(encoding="utf-8")[:-1] + ", doi={10.0000/test}}", encoding="utf-8")
            self.assertEqual(check_bibliography(source, online=True)["status"], "UNAVAILABLE")
            lookup.assert_not_called()

    def test_included_citations_and_inline_bibliography(self):
        source = self.root / "inline.tex"
        source.write_text(r"\input{section}\begin{thebibliography}{1}\bibitem{x}Fixture\end{thebibliography}", encoding="utf-8")
        (self.root / "section.tex").write_text(r"A source \cite{x}.", encoding="utf-8")
        self.assertEqual(check_bibliography(source)["status"], "PASS")
        (self.root / "section.tex").write_text(r"A source \cite{missing}.", encoding="utf-8")
        self.assertEqual(check_bibliography(source)["status"], "FAIL")

    def test_workspace_reuse_and_input_changes_preserve_reviews(self):
        source = self.document()
        output = self.root / "review"
        first = prepare_workspace(str(source), str(output))
        review = first / "comments/author-review.json"
        review.write_text('[{"note":"preserve this review"}]', encoding="utf-8")
        self.assertEqual(prepare_workspace(str(source), str(output)), first)
        with (self.root / "one.bib").open("a", encoding="utf-8") as handle:
            handle.write("\n% revised bibliography")
        second = prepare_workspace(str(source), str(output))
        self.assertNotEqual(first, second)
        self.assertTrue(review.exists())
        self.assertFalse((second / "comments/author-review.json").exists())

    def test_plural_sections_and_math_are_not_prose(self):
        parser = audit.get_parser(str(self.document()))
        content = self.document().read_text(encoding="utf-8")
        sections = parser.split_sections(content)
        self.assertIn("method", sections)
        self.assertIn("result", sections)
        self.assertIn("limitations", sections)
        self.assertIn("Before", parser.clean_text(r"Before \[x=1\] after"))
        support = audit.SCRIPTS_EN / "analyze_sentences.py"
        self.assertTrue(support.is_file(), support)
        spec = importlib.util.spec_from_file_location("_test_sentences", support)
        module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        fixture = self.root / "math.tex"
        fixture.write_text(r"""\section{Methods}
$$
x, y, z, a, b, c, d, e, f, g
$$
We record seed, split, hardware, command, output, input, hash, time, state.
""", encoding="utf-8")
        findings = module.analyze(fixture, None, 60, 3)
        self.assertEqual(len(findings), 1)
        self.assertIn("No sentences", findings[0])

    def test_real_screen_does_not_invent_a_committee(self):
        source = self.document()
        previous = Path.cwd()
        try:
            os.chdir(self.root)
            with contextlib.redirect_stdout(io.StringIO()):
                result = audit.run_deep_review(str(source), focus="methodology")
            workspace = Path(result.artifact_dir)
            self.assertEqual(result.review_status, "review_required")
            for name in ("review_report.md", "peer_review_report.md", "revision_roadmap.md", "overall_assessment.txt"):
                self.assertFalse((workspace / name).exists(), name)
            # Old exported views must not override the current structured findings.
            (workspace / "revision_roadmap.md").write_text("## Priority 1\n- [ ] STALE ISSUE (old; old)", encoding="utf-8")
            requested = workspace / "requested-review.md"
            completed = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS / "render_deep_review_report.py"), str(workspace),
                 "--style", "peer-review", "--output", str(requested)],
                capture_output=True, text=True, encoding="utf-8",
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertTrue(requested.exists())
            from report_generator import render_report, render_peer_review_report
            self.assertTrue(render_report(result, report_style="peer-review").startswith(render_peer_review_report(result)))
            self.assertIn("Check execution", render_report(result, report_style="peer-review"))
            self.assertNotIn("STALE ISSUE", requested.read_text(encoding="utf-8"))
            self.assertFalse((workspace / "review_report.md").exists())
            self.assertFalse((workspace / "peer_review_report.md").exists())
            self.assertFalse((workspace / "committee/consensus.md").exists())
            self.assertEqual(list((workspace / "comments").glob("*.json")), [])
            self.assertEqual(result.issue_bundle, [])
            prompts = json.loads((workspace / "review_prompts.json").read_text(encoding="utf-8"))
            self.assertTrue(all(x["source_kind"] == "script" for x in prompts))
            payload = json.loads(render_json_report(result))
            self.assertEqual(payload["review_recommendation"], "REVIEW_REQUIRED")
        finally:
            os.chdir(previous)


class AuditBoundaryRegressionTests(unittest.TestCase):
    def test_unverified_presets_and_style_are_advisory(self):
        content = r"\author{Alice Example}\begin{abstract}" + "word " * 260 + r"\end{abstract} $x$ \(y\) ZXQ ABCD EFGH IJKL MNOP"
        items = audit._run_checklist(content, "fixture.tex", "en", venue="ieee")
        failures = [item for item in items if not item.passed]
        self.assertTrue(failures)
        self.assertTrue(all(item.advisory for item in failures))
        result = AuditResult("fixture.tex", "en", "gate", checklist=items)
        self.assertEqual(audit_exit_code(result), 0)
        data = json.loads(render_json_report(result))
        self.assertTrue(any(item["advisory"] for item in data["checklist"]))

    def test_confirmed_deterministic_limit_remains_enforceable(self):
        content = r"\begin{abstract}" + "word " * 251 + r"\end{abstract}\begin{IEEEkeywords}a,b,c\end{IEEEkeywords}"
        items = audit._run_checklist(content, "fixture.tex", "en", venue="ieee", venue_rules_confirmed=True)
        failures = [item for item in items if not item.passed and not item.advisory]
        self.assertTrue(any("Abstract word limit" in item.description for item in failures))
        self.assertEqual(audit_exit_code(AuditResult("fixture.tex", "en", "gate", checklist=items)), 1)

    def test_estimated_pages_never_certify_a_page_limit(self):
        items = audit._run_checklist("word " * 4000, "fixture.tex", "en", venue="neurips", venue_rules_confirmed=True)
        page = next(item for item in items if item.description.startswith("Page limit"))
        self.assertTrue(page.advisory)

    def test_missing_finding_is_not_a_verified_repair(self):
        from diff_review_issues import diff_issues
        old = [{"title": "Human review issue", "severity": "major", "root_cause_key": "human-only"}]
        self.assertEqual(diff_issues(old, [])["statuses"][0]["status"], "UNKNOWN")

    def test_reaudit_cannot_close_an_omitted_human_issue(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory(dir=os.environ.get("AGENTHUB_TEST_ROOT")) as temporary:
            baseline = Path(temporary) / "prior.json"
            baseline.write_text("[]", encoding="utf-8")
            old = [{"module": "CLAIMS", "severity": "Major", "message": "Human-only inference concern", "root_cause_key": "human-only"}]
            fresh = AuditResult("fixture.tex", "en", "quick-audit")
            with patch.object(audit, "run_audit", return_value=fresh), patch.object(audit, "_collect_previous_issues", return_value=old), contextlib.redirect_stdout(io.StringIO()):
                result = audit.run_reaudit("fixture.tex", str(baseline))
            self.assertEqual(result.reaudit_data["classifications"][0]["status"], "UNKNOWN")
            self.assertEqual(result.reaudit_data["summary"]["fully_addressed"], 0)
            self.assertEqual(result.reaudit_data["summary"]["unknown"], 1)

    def test_diagnostic_weights_do_not_create_a_confidence_interval(self):
        from scoring_model import RegressionScorer
        for model in (RegressionScorer(), RegressionScorer({"soundness": 1.0})):
            self.assertIsNone(model.predict({"soundness": 7.0}).confidence_interval)

    def test_diagnostic_labels_do_not_predict_acceptance(self):
        from scholar_eval import get_readiness_label
        self.assertNotIn("Accept", get_readiness_label(10.0))
        self.assertNotIn("ready", get_readiness_label(10.0).lower())

    def test_empty_tool_error_is_not_a_scientific_critical_finding(self):
        payload = json.dumps({"status": "ERROR", "message": "External checker produced no parseable diagnostics", "issues": []})
        findings = parse_script_output("format", payload)
        self.assertEqual(findings, [])
        self.assertEqual(output_status(payload, 1, "", findings), "error")
        result = AuditResult("fixture.tex", "en", "gate", check_runs=[{"check": "format", "status": "error"}])
        self.assertEqual(audit_exit_code(result), 2)
        self.assertEqual(json.loads(render_json_report(result))["verdict"], "UNKNOWN")

    def test_unavailable_requested_section_is_not_passed(self):
        for payload in (json.dumps({"status": "UNAVAILABLE", "issues": []}), "% GRAMMAR: [UNAVAILABLE] Requested section not located"):
            findings = parse_script_output("grammar", payload)
            self.assertEqual(findings, [])
            self.assertEqual(output_status(payload, 2, "", findings), "skipped")

    def test_parsed_source_error_remains_a_real_blocker(self):
        payload = json.dumps({"status": "ERROR", "issues": [{"level": "error", "line": 4, "message": "Undefined reference target"}]})
        findings = parse_script_output("references", payload)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].severity, "Critical")
        self.assertEqual(output_status(payload, 1, "", findings), "findings")

    def test_orchestrator_retains_tool_failure_without_inventing_an_issue(self):
        from unittest.mock import patch
        payload = json.dumps({"status": "ERROR", "message": "External format checker failed", "issues": []})
        with tempfile.TemporaryDirectory(dir=os.environ.get("AGENTHUB_TEST_ROOT")) as temporary:
            source = Path(temporary) / "fixture.tex"
            source.write_text(r"\documentclass{article}\begin{document}A bounded source check.\end{document}", encoding="utf-8")
            with patch.object(audit, "_resolve_script", return_value=Path("fixture-checker.py")), patch.object(audit, "_run_check_script", return_value=(1, payload, "")), contextlib.redirect_stdout(io.StringIO()):
                result = audit.run_audit(str(source), mode="gate")
            self.assertEqual(result.issues, [])
            self.assertTrue(any(item["status"] == "error" and item["detail"] for item in result.check_runs))
            self.assertEqual(audit_exit_code(result), 2)


if __name__ == "__main__":
    unittest.main()
