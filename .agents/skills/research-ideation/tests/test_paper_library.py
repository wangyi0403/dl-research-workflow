"""Exercise local paper-library boundaries on synthetic projects only."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


class ProjectCase(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=os.environ.get("AGENTHUB_TEST_ROOT"))
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve() / "研究项目"
        self.root.mkdir()
        (self.root / "AGENTS.md").touch()
        (self.root / "skill-manifest.json").write_text("{}", encoding="utf-8")
        self.base = self.root / "literature"

    def run_cli(self, script, *args, reject=False):
        result = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(SCRIPTS / script), "--project", ".", *args],
            cwd=self.root, text=True, encoding="utf-8", capture_output=True, timeout=10,
        )
        if reject:
            self.assertEqual(result.returncode, 2, result.stdout or result.stderr)
            self.assertFalse(result.stdout)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def init(self, name, *args, reject=False):
        return self.run_cli("init_paper_library.py", "--paper-id", name, *args, reject=reject)


class LibraryTests(ProjectCase):
    def test_project_and_dry_run(self):
        self.assertEqual(self.init("论文一", "--dry-run")["status"], "planned")
        (self.root / "skill-manifest.json").unlink()
        self.init("论文一", reject=True)
        self.assertFalse(self.base.exists())
        self.assertFalse((self.root / "data").exists())

    def test_separate_papers_preserve_existing_material(self):
        self.base.mkdir(parents=True)
        legacy = self.base / "paper.pdf"
        legacy.write_bytes(b"legacy")
        for name in ("论文一", "B-2.c_3"):
            folder = self.base / name
            self.assertEqual(Path(self.init(name)["library"]), folder)
            marker = folder / ".paper-library"
            self.assertEqual(marker.read_bytes(), b"")
            stamp = marker.stat().st_mtime_ns
            (folder / "paper.pdf").write_bytes(name.encode())
            self.assertEqual(self.init(name)["status"], "reused")
            self.assertEqual(marker.stat().st_mtime_ns, stamp)
            self.assertEqual((folder / "paper.pdf").read_bytes(), name.encode())
        self.assertEqual(legacy.read_bytes(), b"legacy")
        self.assertFalse((self.base / "_shared").exists())
        self.assertFalse((self.root / "data").exists())

    def test_data_and_existing_collections_stay_separate(self):
        prior = self.root / "data" / "literature" / "P1"
        prior.mkdir(parents=True)
        item = prior / "prior.md"
        item.write_bytes(b"previous reference")
        (prior / ".paper-library").touch()
        self.assertEqual(Path(self.init("P1")["library"]), self.base / "P1")
        self.assertFalse((self.base / "P1" / item.name).exists())
        self.assertEqual(item.read_bytes(), b"previous reference")

    def test_no_takeover_or_marker_overwrite(self):
        folder = self.base / "P1"
        folder.mkdir(parents=True)
        (folder / "note.md").write_bytes(b"keep")
        self.init("P1", reject=True)
        marker = folder / ".paper-library"
        self.assertFalse(marker.exists())
        marker.write_bytes(b"occupied")
        self.init("P1", reject=True)
        self.assertEqual(marker.read_bytes(), b"occupied")

    def test_invalid_id_never_creates_parent(self):
        for name in ("", ".", "..", "../P", r"..\P", "D:P", "a/b", "_shared", "CON", "Nul.x", "P.", "a" * 65):
            with self.subTest(name=name):
                self.init(name, reject=True)
        self.assertFalse(self.base.exists())
        self.assertFalse((self.root / "data").exists())

    def test_marker_cannot_be_a_link(self):
        folder = self.base / "P1"
        folder.mkdir(parents=True)
        (folder / ".paper-library").hardlink_to(self.root / "AGENTS.md")
        self.init("P1", reject=True)
        self.assertEqual((self.root / "AGENTS.md").read_bytes(), b"")


if __name__ == "__main__":
    unittest.main()
