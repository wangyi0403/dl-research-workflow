"""Exercise file integrity before and after relocating an actual local package."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "verify_package.py"


class PackageTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(
            prefix="agenthub-package-", dir=os.environ.get("AGENTHUB_TEST_ROOT")
        )
        self.addCleanup(self.temporary.cleanup)
        root = Path(self.temporary.name)
        self.package = root / "staged"
        self.remote_copy = root / "fresh location" / "candidate"
        self.package.mkdir()
        (self.package / "inputs").mkdir()
        (self.package / "inputs" / "values.txt").write_text("3\n5\n", encoding="utf-8")
        (self.package / "make_table.py").write_text(
            "from pathlib import Path\n"
            "print(sum(map(int, Path('inputs/values.txt').read_text().splitlines())))\n",
            encoding="utf-8",
        )

    def verify(self, root, *flags):
        return subprocess.run(
            [sys.executable, "-X", "utf8", "-B", str(SCRIPT), str(root), *flags],
            capture_output=True, text=True, encoding="utf-8", timeout=20,
        )

    def test_relocated_inventory_and_repeatable_result(self):
        result = self.verify(self.package, "--write")
        self.assertEqual(result.returncode, 0, result.stderr)
        shutil.copytree(self.package, self.remote_copy)
        (self.package / "inputs" / "values.txt").write_text("99\n", encoding="utf-8")
        result = self.verify(self.remote_copy)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        replay = subprocess.run(
            [sys.executable, "-B", "make_table.py"], cwd=self.remote_copy,
            capture_output=True, text=True, timeout=20, check=True,
        )
        self.assertEqual(replay.stdout.strip(), "8")

    def test_modified_missing_and_added_files_are_detected(self):
        self.assertEqual(self.verify(self.package, "--write").returncode, 0)
        shutil.copytree(self.package, self.remote_copy)
        (self.remote_copy / "inputs" / "values.txt").write_text("9\n", encoding="utf-8")
        (self.remote_copy / "make_table.py").unlink()
        (self.remote_copy / "unlisted.txt").write_text("extra\n", encoding="utf-8")
        result = self.verify(self.remote_copy)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("changed: inputs/values.txt", result.stdout)
        self.assertIn("missing: make_table.py", result.stdout)
        self.assertIn("extra: unlisted.txt", result.stdout)

    def test_manifest_remains_frozen(self):
        self.assertEqual(self.verify(self.package, "--write").returncode, 0)
        manifest = self.package / "release-checksums.json"
        original = manifest.read_bytes()
        self.assertNotEqual(self.verify(self.package, "--write").returncode, 0)
        self.assertEqual(manifest.read_bytes(), original)

    def test_manifest_entry_cannot_read_outside_package(self):
        self.assertEqual(self.verify(self.package, "--write").returncode, 0)
        manifest = self.package / "release-checksums.json"
        entries = json.loads(manifest.read_text(encoding="utf-8"))
        entries["../outside.txt"] = "0" * 64
        manifest.write_text(json.dumps(entries), encoding="utf-8")
        result = self.verify(self.package)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("missing: ../outside.txt", result.stdout)
