"""Check deployment boundaries, profile selection and native adapter copies."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "tools/project.py"

class DeploymentTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="research-deployment-")
        self.addCleanup(self.temporary.cleanup)
        self.target = Path(self.temporary.name) / "study"

    def command(self, *args):
        return subprocess.run([sys.executable, "-B", str(TOOL), *map(str, args)], capture_output=True, text=True, encoding="utf-8")

    def test_palette_files_are_study_local(self):
        import importlib.util
        from unittest.mock import patch
        spec = importlib.util.spec_from_file_location("portable_project", TOOL)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        files = module.files_under

        def with_mapping(folder):
            paths = files(folder)
            if folder == ROOT / "resources":
                paths.extend(folder / name for name in ("palette-main.json", "palette-main.lock"))
            return paths

        with patch.object(module, "files_under", side_effect=with_mapping):
            module.prepare(self.target, "init", ["figures"], [], "generic", False)
        self.assertFalse(list((self.target / "resources").glob("palette-main.*")))
        self.assertTrue((self.target / "resources/palette-demo.png").is_file())

    def test_dry_run_creates_nothing(self):
        result = self.command("init", self.target, "--profile", "research", "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.target.exists())

    def test_library_setup_preserves_preexisting_references(self):
        folder = self.target / "literature"
        folder.mkdir(parents=True)
        local = folder / "source.md"
        local.write_bytes(b"Existing local evidence")
        result = self.command("init", self.target, "--profile", "research")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((folder / ".gitkeep").is_file())
        self.assertEqual(local.read_bytes(), b"Existing local evidence")
        for item in ("figures.pptx", "data/prepare.py", "data/README.md", "results/figures/README.md"):
            self.assertEqual((self.target / item).read_bytes(), (ROOT / item).read_bytes())
        self.assertFalse((self.target / "figures").exists())
        self.assertTrue((self.target / "data").is_dir())
        self.assertFalse((self.target / "data" / "literature").exists())
        self.assertTrue((self.target / ".agents/skills/research-ideation/scripts/scan_literature.py").is_file())

    def test_existing_composition_is_never_replaced(self):
        self.target.mkdir()
        existing = self.target / "figures.pptx"
        existing.write_bytes(b"work in progress")
        result = self.command("init", self.target)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(existing.read_bytes(), b"work in progress")
        self.assertEqual(list(self.target.iterdir()), [existing])

    def test_conflict_is_detected_before_writes(self):
        self.target.mkdir()
        existing = self.target / "AGENTS.md"
        existing.write_text("Existing study rules", encoding="utf-8")
        result = self.command("init", self.target)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(existing.read_text(encoding="utf-8"), "Existing study rules")
        self.assertEqual(list(self.target.iterdir()), [existing])

    def test_research_then_writing_adds_runtime_without_rewriting_state(self):
        result = self.command("init", self.target, "--profile", "research")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(list((self.target / ".agents/skills").iterdir())), 8)
        self.assertFalse((self.target / ".agenthub/runtime").exists())
        record = self.target / "docs/00_start.md"
        record.write_text(record.read_text(encoding="utf-8") + "\nStudy-specific decision\n", encoding="utf-8")
        before = record.read_bytes()
        result = self.command("add", self.target, "--profile", "writing")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(record.read_bytes(), before)
        self.assertEqual(len(list((self.target / ".agenthub/runtime/latex-paper-en/scripts").glob("*.py"))), 10)
        result = self.command("check", self.target)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_claude_adapter_matches_canonical_skills(self):
        result = self.command("init", self.target, "--agent", "claude", "--profile", "research")
        self.assertEqual(result.returncode, 0, result.stderr)
        for source in (self.target / ".agents/skills").rglob("SKILL.md"):
            counterpart = self.target / ".claude/skills" / source.relative_to(self.target / ".agents/skills")
            self.assertEqual(source.read_bytes(), counterpart.read_bytes())
        state = json.loads((self.target / ".agenthub/project.json").read_text(encoding="utf-8"))
        self.assertEqual(state["agent"], "claude")
        self.assertNotIn(str(ROOT), json.dumps(state))

    def test_project_cannot_republish_its_study_as_a_template(self):
        build = self.command("init", self.target)
        self.assertEqual(build.returncode, 0, build.stderr)
        (self.target / "docs/00_start.md").write_text("Private study", encoding="utf-8")
        other = self.target.parent / "other"
        result = subprocess.run([sys.executable, "-B", str(self.target / "tools/project.py"),
                                 "init", str(other)], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("original distribution checkout", result.stderr)
        self.assertFalse(other.exists())

    def test_repository_self_target_is_rejected(self):
        result = self.command("init", ROOT, "--dry-run")
        self.assertNotEqual(result.returncode, 0)

    def test_deployments_preserve_upstream_licenses_and_detect_missing_notice(self):
        for profile in ("research", "full"):
            with self.subTest(profile=profile):
                target = self.target.parent / profile
                result = self.command("init", target, "--profile", profile)
                self.assertEqual(result.returncode, 0, result.stderr)
                for source in (ROOT / "licenses").glob("*.txt"):
                    self.assertEqual(source.read_bytes(), (target / "licenses" / source.name).read_bytes())
                missing = target / "licenses/Orchestra-Research-MIT.txt"
                missing.unlink()
                result = self.command("check", target)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Missing upstream license", result.stdout)
                result = self.command("add", target, "--profile", profile)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(missing.read_bytes(), (ROOT / "licenses" / missing.name).read_bytes())
                result = self.command("check", target)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_file_contract_interfaces_do_not_create_vendor_global_configuration(self):
        for agent in ("codex", "dsh", "zcode", "generic"):
            with self.subTest(agent=agent):
                target = self.target.parent / agent
                result = self.command("init", target, "--agent", agent, "--profile", "research")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertTrue((target / "AGENTS.md").is_file())
                self.assertTrue((target / "AI_START.md").is_file())
                self.assertFalse((target / ".zcode").exists())
                self.assertFalse((target / ".dsh").exists())
                self.assertFalse((target / ".claude").exists())

    def test_add_without_agent_preserves_existing_native_adapter(self):
        result = self.command("init", self.target, "--agent", "claude", "--profile", "research")
        self.assertEqual(result.returncode, 0, result.stderr)
        result = self.command("add", self.target, "--profile", "writing")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.target / ".claude/skills/paper-audit/SKILL.md").is_file())
        state = json.loads((self.target / ".agenthub/project.json").read_text(encoding="utf-8"))
        self.assertEqual(state["agent"], "claude")

if __name__ == "__main__":
    unittest.main()
