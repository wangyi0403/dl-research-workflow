"""Check when the project wrapper creates temporary and cache directories."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


RUN_PROJECT = Path(__file__).resolve().parents[1] / "scripts" / "run_project.py"


class RunProjectTests(unittest.TestCase):
    def test_only_the_process_temp_directory_is_eagerly_created(self):
        with tempfile.TemporaryDirectory(
            prefix="agenthub-run-project-", dir=os.environ.get("AGENTHUB_TEST_ROOT")
        ) as folder:
            root = Path(folder).resolve()
            (root / "AGENTS.md").touch()
            (root / "skill-manifest.json").write_text("{}", encoding="utf-8")
            command = (
                "import os; from pathlib import Path; "
                "temp = Path(os.environ['TEMP']); "
                "assert temp.is_dir() and temp == Path.cwd() / 'tmp' / 'process'; "
                "cache = Path(os.environ['MPLCONFIGDIR']); "
                "assert cache == Path.cwd() / 'tmp' / 'cache' / 'matplotlib'; "
                "assert not cache.exists()"
            )
            result = subprocess.run(
                [sys.executable, "-B", str(RUN_PROJECT), "--project", str(root),
                 "--", sys.executable, "-B", "-c", command],
                capture_output=True, text=True, timeout=10,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(list((root / "tmp").iterdir()), [root / "tmp" / "process"])
