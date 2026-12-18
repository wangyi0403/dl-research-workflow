"""Regression tests for cross-round finding comparisons and repair evidence."""

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import audit
from diff_review_issues import diff_issues
from report_generator import AuditIssue, AuditResult, render_json_report, render_report


class ReauditTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(dir=os.environ.get("AGENTHUB_TEST_ROOT"))
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def compare(self, baseline, findings):
        fresh = AuditResult("revised.tex", "en", "quick-audit", issues=findings)
        with patch.object(audit, "run_audit", return_value=fresh), contextlib.redirect_stdout(io.StringIO()):
            return audit.run_reaudit("revised.tex", str(baseline))

    def test_both_paths_compare_observed_severity_without_asserting_repair(self):
        baseline = self.root / "prior.json"
        for before, after, change, status in [
            ("minor", "Major", "INCREASED", "NOT_ADDRESSED"),
            ("MODERATE", "Critical", "INCREASED", "NOT_ADDRESSED"),
            (" major ", "Major", "UNCHANGED", "NOT_ADDRESSED"),
            ("major", "Moderate", "DECREASED", "PARTIALLY_ADDRESSED"),
            ("moderate", "Minor", "DECREASED", "PARTIALLY_ADDRESSED"),
            (None, "Minor", "UNRANKED", "UNKNOWN"),
            ("major", "unknown", "UNRANKED", "UNKNOWN"),
        ]:
            with self.subTest(before=before, after=after):
                prior = {"root_cause_key": "scope", "title": "Unverified cohort size", "severity": before}
                current = {**prior, "severity": after}
                baseline.write_text(json.dumps([prior]), encoding="utf-8")
                direct = diff_issues([prior], [current])["statuses"][0]
                issue = AuditIssue("REVIEW", 9, after, "P1", prior["title"])
                result = self.compare(baseline, [issue])
                data = json.loads(render_json_report(result))["reaudit_data"]
                for row in (direct, data["classifications"][0]):
                    self.assertEqual(row["status"], status)
                    self.assertEqual(row["severity_change"], change)
                    self.assertTrue(row["verification_required"])
                self.assertEqual(data["summary"]["fully_addressed"], 0)
                self.assertEqual(data["summary"]["verification_required"], 1)
                report = render_report(result)
                self.assertIn(change, report)
                self.assertIn("Line 9", report)
                self.assertNotIn("All prior issues resolved", report)
                self.assertNotIn("Ready for next step", report)

    def test_absence_and_optional_suggestion_cannot_close_prior_issue(self):
        old = {"root_cause_key": "protocol", "title": "Baseline leakage", "severity": "major"}
        optional = {**old, "type": "suggestion"}
        direct = diff_issues([old], [optional])
        self.assertEqual(direct["statuses"][0]["status"], "UNKNOWN")
        self.assertEqual(direct["optional_suggestions"], [optional])
        baseline = self.root / "prior.json"
        baseline.write_text(json.dumps({"issue_bundle": [old, optional]}), encoding="utf-8")
        result = self.compare(baseline, [])
        self.assertEqual(result.reaudit_data["prior_issue_count"], 1)
        self.assertEqual(result.reaudit_data["summary"]["unknown"], 1)
        report = render_report(result)
        self.assertIn("NOT_REPORTED", report)
        self.assertNotIn("All prior issues resolved", report)
        self.assertNotIn("Ready for next step", report)

    def test_distinct_consequences_with_one_cause_survive_reordered_findings(self):
        first = {"root_cause_key": "counts", "source_section": "abstract", "title": "N", "severity": "minor"}
        second = {**first, "source_section": "results", "severity": "major"}
        new = {**first, "source_section": "figure"}
        diff = diff_issues([first, second], [second, new, {**first, "severity": "major"}])
        self.assertEqual([r["severity_change"] for r in diff["statuses"]], ["INCREASED", "UNCHANGED"])
        self.assertEqual(diff["new_issues"], [new])

    def test_automated_baselines_roundtrip_without_picking_up_other_bundles(self):
        old = AuditIssue("REFERENCES", 7, "Major", "P1", "Unresolved label")
        quick = AuditResult("prior.tex", "en", "quick-audit", issues=[old])
        (self.root / "final_issues.json").write_text('[{"title":"Unrelated"}]', encoding="utf-8")
        for suffix, output in [("md", render_report(quick)), ("json", render_json_report(quick))]:
            with self.subTest(suffix=suffix):
                baseline = self.root / f"quick.{suffix}"
                baseline.write_text(output, encoding="utf-8")
                data = self.compare(baseline, [old]).reaudit_data
                self.assertEqual(data["prior_issue_count"], 1)
                self.assertEqual(data["classifications"][0]["severity_change"], "UNCHANGED")
                self.assertEqual(data["new_issues"], [])

    def test_markdown_summary_does_not_duplicate_structured_findings(self):
        baseline = Path(__file__).parent / "fixtures" / "previous_review_report.md"
        data = self.compare(baseline, []).reaudit_data
        self.assertEqual(data["prior_issue_count"], 2)
        self.assertEqual(data["summary"]["unknown"], 2)

    def test_unrelated_script_messages_are_not_partial_repairs_of_human_findings(self):
        baseline = Path(__file__).parent / "fixtures" / "previous_final_issues.json"
        alerts = [
            AuditIssue("LOGIC", 15, "Minor", "P2", "Conclusion lacks implications or broader impact statement."),
            AuditIssue("EXPERIMENT", 11, "Minor", "P2", "No efficiency comparison is mentioned."),
        ]
        data = self.compare(baseline, alerts).reaudit_data
        self.assertEqual(data["summary"]["unknown"], 2)
        self.assertEqual(data["summary"]["partially_addressed"], 0)
        self.assertEqual(len(data["new_issues"]), 2)

    def test_equally_plausible_alerts_need_manual_alignment(self):
        baseline = self.root / "prior.json"
        baseline.write_text('[{"title":"Unresolved label","severity":"major"}]', encoding="utf-8")
        alerts = [AuditIssue("REFERENCES", i, "Minor", "P2", "Unresolved label") for i in (1, 2)]
        data = self.compare(baseline, alerts).reaudit_data
        self.assertEqual(data["summary"]["unknown"], 1)
        self.assertEqual(len(data["new_issues"]), 2)

    def test_empty_screen_does_not_inherit_an_unrelated_sidecar(self):
        (self.root / "final_issues.json").write_text('[{"title":"Unrelated"}]', encoding="utf-8")
        baseline = self.root / "empty.md"
        baseline.write_text(render_report(AuditResult("old.tex", "en", "quick-audit")), encoding="utf-8")
        self.assertEqual(self.compare(baseline, []).reaudit_data["prior_issue_count"], 0)

    def test_unrecognized_baseline_never_produces_a_readiness_statement(self):
        baseline = self.root / "prior.md"
        baseline.write_text("No usable baseline", encoding="utf-8")
        report = render_report(self.compare(baseline, []))
        self.assertIn("Check the baseline", report)
        self.assertNotIn("Ready for next step", report)


if __name__ == "__main__":
    unittest.main()
