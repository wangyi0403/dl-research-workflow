"""Check selection boundaries and byte-level evidence matching using synthetic files."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "scan_literature.py"


class ScanTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=os.environ.get("AGENTHUB_TEST_ROOT"))
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "literature"
        self.root.mkdir()

    def run_scan(self, *args, reject=False):
        result = subprocess.run([sys.executable, "-B", str(SCRIPT), *map(str, args)],
                                capture_output=True, text=True, encoding="utf-8", timeout=10)
        if reject:
            self.assertEqual(result.returncode, 2, result.stdout)
            self.assertFalse(result.stdout)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_acquisition_table_and_incremental_bytes(self):
        nested = self.root / "topic"
        nested.mkdir()
        paper = self.root / "paper.md"
        paper.write_bytes(b"first edition")
        copy = nested / "other-name.MD"
        copy.write_bytes(paper.read_bytes())
        prior = hashlib.sha256(paper.read_bytes()).hexdigest()
        current = hashlib.sha256(b"revision").hexdigest()
        evidence = self.root / "report.md"
        evidence.write_text(
            f"An unrelated mention: {current}\n"
            "| Evidence ID | 获取状态 | 文件位置、大小、SHA-256、页数及解析 | 核验 |\n"
            "|---|---|---|---|\n"
            f"| E1 | saved-unverified | old.md `{prior.upper()}` | {current} |\n",
            encoding="utf-8")
        args = (self.root, "--evidence", evidence)
        first = self.run_scan(*args)
        self.assertEqual(len(first["groups"]), 1)
        self.assertEqual(set(first["groups"][0]["paths"]), {"paper.md", "topic/other-name.MD"})
        self.assertEqual(first["groups"][0]["evidence_ids"], ["E1"])
        self.assertEqual(first["groups"][0]["status"], "seen")
        paper.write_bytes(b"revision")
        rows = {row["sha256"]: row for row in self.run_scan(*args)["groups"]}
        self.assertEqual(rows[current]["status"], "pending")
        self.assertEqual(rows[prior]["paths"], ["topic/other-name.MD"])

    def test_hidden_files_and_bad_containers(self):
        hidden = self.root / ".private"
        hidden.mkdir()
        (hidden / "hidden.md").write_bytes(b"hidden")
        (self.root / "bad.PDF").write_bytes(b"<html>Access required</html>")
        (self.root / "bad.docx").write_bytes(b"broken")
        (self.root / "empty.tex").touch()
        files = sorted(self.root.rglob("*"))
        result = self.run_scan(self.root)
        self.assertEqual(len(result["groups"]), 3)
        self.assertEqual({i["reason"] for i in result["issues"]},
                         {"empty_file", "missing_pdf_header", "unsupported_container"})
        self.assertEqual(files, sorted(self.root.rglob("*")))

    def test_paper_selection_and_shared_file(self):
        paper = self.root / "P1"
        paper.mkdir()
        (paper / ".paper-library").touch()
        (paper / "notes.txt").write_bytes(b"one")
        self.run_scan(self.root, reject=True)
        self.assertEqual(len(self.run_scan(paper)["groups"]), 1)
        shared = self.root / "_shared"
        shared.mkdir()
        item = shared / "E1.md"
        item.write_bytes(b"public")
        self.run_scan(shared, reject=True)
        self.assertEqual(self.run_scan(item)["groups"][0]["paths"], ["E1.md"])

    def test_same_bytes_do_not_merge_paper_records(self):
        report = self.root.parent / "03.md"
        digest = hashlib.sha256(b"common").hexdigest()
        report.write_text("| Evidence ID | SHA-256 |\n|---|---|\n"
                          f"| P1:E1 | {digest} |\n| P10:E3 | {digest} |\n", encoding="utf-8")
        for name in ("P1", "P2", "_shared"):
            folder = self.root / name
            folder.mkdir()
            (folder / "source.md").write_bytes(b"common")
            if name != "_shared":
                (folder / ".paper-library").touch()
        args = ("--evidence", report)
        self.assertEqual(self.run_scan(self.root / "P1", *args)["groups"][0]["evidence_ids"], ["P1:E1"])
        self.assertEqual(self.run_scan(self.root / "P2", *args)["groups"][0]["status"], "pending")
        self.run_scan(self.root / "P1", *args, "--paper-id", "P10", reject=True)
        shared = self.root / "_shared/source.md"
        self.assertEqual(self.run_scan(shared, *args)["groups"][0]["evidence_ids"], [])
        result = self.run_scan(shared, *args, "--paper-id", "P10")
        self.assertEqual(result["groups"][0]["evidence_ids"], ["P10:E3"])

    def test_link_exclusion(self):
        outside = self.root.parent / "outside.md"
        outside.write_bytes(b"outside")
        alias = self.root / "link.md"
        try:
            alias.symlink_to(outside)
        except OSError:
            os.link(outside, alias)
        self.assertEqual(self.run_scan(self.root)["groups"], [])
        self.run_scan(alias, reject=True)
        self.run_scan(self.root, "--evidence", alias, reject=True)


if __name__ == "__main__":
    unittest.main()
