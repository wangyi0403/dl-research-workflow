"""Exercise successful, failed and interrupted commands without training dependencies."""
import csv
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RUNNER = Path(__file__).resolve().parents[1] / "scripts/run_recorded.py"
REGISTRY_HEADER = (
    "experiment_id,status,claim_id,config_path,config_sha256,dataset_version,"
    "split,seed,code_revision,environment,hardware,command,started_at,ended_at,"
    "log_path,result_path,result_sha256,state_path,checkpoint_path,metrics,notes\n"
)


class RecordedRunTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="agenthub-run-", dir=os.environ.get("AGENTHUB_TEST_ROOT"))
        self.root = Path(self.temporary.name)
        for folder in ["experiments/configs", "experiments/registry", "results/data"]:
            (self.root / folder).mkdir(parents=True)
        (self.root / "experiments/configs/run.json").write_text('{"seed":7}', encoding="utf-8")
        (self.root / "experiments/registry/experiments.csv").write_text(REGISTRY_HEADER, encoding="utf-8")

    def tearDown(self):
        self.temporary.cleanup()

    def execute(self, code, *, run_id="test-run", timeout=None, seed="7", extra_outputs=()):
        args = [sys.executable, "-B", str(RUNNER), "run", "--project", str(self.root), "--id", run_id,
                "--config", "experiments/configs/run.json", "--claim", "C1", "--dataset-version", "synthetic-v1",
                "--split", "test", "--seed", seed, "--code-revision", "fixture-v1",
                "--expect", "results/data/output.json"]
        for output in extra_outputs:
            args += ["--expect", output]
        if timeout is not None:
            args += ["--timeout", str(timeout)]
        return subprocess.run(args + ["--", sys.executable, "-B", "-c", code], capture_output=True, text=True, timeout=10)

    def state(self):
        return json.loads((self.root / "results/logs/test-run/state.json").read_text(encoding="utf-8"))

    def rows(self):
        with (self.root / "experiments/registry/experiments.csv").open(newline="", encoding="utf-8") as handle:
            return list(csv.DictReader(handle))

    def test_invalid_preflight_leaves_no_run_artifacts(self):
        registry = self.root / "experiments/registry/experiments.csv"
        registry.write_text("experiment_id,status\n", encoding="utf-8")
        refused = self.execute("raise AssertionError('must not launch')")
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("required provenance fields", refused.stderr)
        self.assertFalse((self.root / "results/logs").exists())

        registry.write_text(REGISTRY_HEADER, encoding="utf-8")
        for timeout in (float("nan"), float("inf")):
            with self.subTest(timeout=timeout):
                refused = self.execute("raise AssertionError('must not launch')", timeout=timeout)
                self.assertNotEqual(refused.returncode, 0)
                self.assertIn("finite and positive", refused.stderr)
                self.assertFalse((self.root / "results/logs").exists())

    def test_success_has_output_hash_and_complete_registry(self):
        result = self.execute("from pathlib import Path; Path('results/data/output.json').write_text('{\"value\":1}')")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.state()["status"], "COMPLETE")
        self.assertIn("results/data/output.json", self.state()["output_hashes"])
        self.assertEqual(self.rows()[0]["status"], "COMPLETE")

    def test_execution_identity_is_frozen_before_child_runs(self):
        result = self.execute(
            "import json; from pathlib import Path; "
            "s=json.loads(Path('results/logs/test-run/state.json').read_text()); "
            "assert s['run_metadata']['seed']=='7'; "
            "assert s['run_metadata']['claim_id']=='C1'; "
            "Path('results/data/output.json').write_text('{}')"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        state = self.state()
        row = self.rows()[0]
        self.assertEqual(state["schema_version"], 2)
        for name, original in state["run_metadata"].items():
            self.assertEqual(original, row[name], name)

    def test_deterministic_run_records_no_random_seed(self):
        result = self.execute("from pathlib import Path; Path('results/data/output.json').write_text('{}')",
                              seed="not-applicable")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.state()["run_metadata"]["seed"], "not-applicable")
        self.assertEqual(self.rows()[0]["seed"], "not-applicable")

    def test_selected_downstream_artifact_integrity(self):
        result = self.execute(
            "from pathlib import Path; Path('results/data/output.json').write_text('{}'); "
            "Path('results/data/model.bin').write_bytes(b'original checkpoint')",
            extra_outputs=("results/data/model.bin",),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        state_path = self.root / "results/logs/test-run/state.json"
        original_state = state_path.read_bytes()
        original_registry = (self.root / "experiments/registry/experiments.csv").read_bytes()

        def verify(artifact="results/data/model.bin"):
            return subprocess.run(
                [sys.executable, "-B", str(RUNNER), "verify", "--project", str(self.root),
                 "--id", "test-run", "--artifact", artifact],
                capture_output=True, text=True, timeout=10,
            )

        self.assertEqual(verify().returncode, 0)
        checkpoint = self.root / "results/data/model.bin"
        checkpoint.write_bytes(b'replaced checkpoint')
        self.assertIn("Artifact hash mismatch", verify().stderr)
        checkpoint.unlink()
        self.assertIn("Required artifact is missing", verify().stderr)
        self.assertIn("No frozen output hash", verify("results/data/undeclared.bin").stderr)
        self.assertEqual(state_path.read_bytes(), original_state)
        self.assertEqual((self.root / "experiments/registry/experiments.csv").read_bytes(), original_registry)

    def test_failed_child_keeps_traceback_and_registry(self):
        result = self.execute("raise RuntimeError('deliberate failure')")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(self.state()["status"], "FAILED")
        self.assertEqual(self.rows()[0]["status"], "FAILED")
        self.assertIn("deliberate failure", (self.root / "results/logs/test-run/stderr.log").read_text())

    def test_missing_output_does_not_pass(self):
        result = self.execute("print('finished')")
        self.assertEqual(result.returncode, 1)
        self.assertIn("missing", self.state()["failure_reason"])

    def test_stale_output_prevents_execution(self):
        output = self.root / "results/data/output.json"
        output.write_text("prior evidence", encoding="utf-8")
        result = self.execute("raise RuntimeError('must not execute')")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(output.read_text(), "prior evidence")
        self.assertEqual(self.rows(), [])

    def test_timeout_records_failure(self):
        result = self.execute("import time; time.sleep(30)", timeout=0.15)
        self.assertEqual(result.returncode, 124)
        self.assertEqual(self.state()["status"], "FAILED")
        self.assertLess(self.state()["elapsed_seconds"], 5)

    def test_duplicate_id_preserves_first_failure(self):
        self.execute("raise RuntimeError('original')")
        state_path = self.root / "results/logs/test-run/state.json"
        before = state_path.read_bytes()
        result = self.execute("print('must not execute')")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(state_path.read_bytes(), before)
        self.assertEqual(len(self.rows()), 1)

    def test_config_change_invalidates_result(self):
        result = self.execute("from pathlib import Path; Path('experiments/configs/run.json').write_text('{}'); Path('results/data/output.json').write_text('{}')")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Config changed", self.state()["failure_reason"])
        self.assertEqual((self.root / "results/logs/test-run/config.snapshot").read_text(), '{"seed":7}')

    def test_registry_identity_survives_missing_logs(self):
        registry = self.root / "experiments/registry/experiments.csv"
        with registry.open(encoding="utf-8-sig") as handle:
            fields = next(csv.reader(handle))
        with registry.open("a", newline="", encoding="utf-8") as handle:
            csv.DictWriter(handle, fieldnames=fields).writerow({"experiment_id": "test-run", "status": "COMPLETE"})
        result = self.execute("print('must not run')")
        self.assertEqual(result.returncode, 2)
        self.assertFalse((self.root / "results/logs/test-run").exists())
        self.assertEqual(self.rows()[0]["status"], "COMPLETE")

    def test_status_reads_without_relaunch(self):
        self.execute("raise RuntimeError('original')")
        result = subprocess.run([sys.executable, "-B", str(RUNNER), "status", "--project", str(self.root), "--id", "test-run"], capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["status"], "FAILED")
        self.assertEqual(len(self.rows()), 1)


if __name__ == "__main__":
    unittest.main()
