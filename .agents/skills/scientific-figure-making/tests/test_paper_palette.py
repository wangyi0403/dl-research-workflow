"""Check manuscript scope independently of plotting order or the current process."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from paper_palette import paper_palette, select_palette


class PaletteTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.folder = self.root / "resources"
        self.folder.mkdir()
        profile = next(p / "resources/author-figure-style.json" for parent in SCRIPTS.parents
                       for p in (parent, parent / "templates/research-deep-learning-project")
                       if (p / "resources/author-figure-style.json").is_file())
        (self.folder / profile.name).write_bytes(profile.read_bytes())

    def test_types_and_counts(self):
        for kind, n, expected in [("line", 1, "Xiaomi"), ("scatter", 2, "Xiaomi"),
                                  ("line", 3, "Google"), ("line", 4, "Google"),
                                  ("line", 5, "Microsoft"), ("bar", 2, "Google"),
                                  ("diagram", 4, "Microsoft"), ("box", 3, "Google")]:
            self.assertEqual(select_palette(kind, n), expected)
        with self.assertRaises(ValueError):
            paper_palette(["value"], kind="heatmap", root=self.root)

    def test_reordered_subset_and_growth(self):
        p = self.folder / "palette-main.json"
        first = paper_palette(["Y", "Z", "X"], root=self.root, max_series=5)
        old = p.read_bytes()
        self.assertEqual(first["preset"], "Microsoft")
        check = subprocess.run([sys.executable, "-B", SCRIPTS/"paper_palette.py", "X", "Y"],
                               cwd=self.root, capture_output=True, check=True, text=True)
        second = json.loads(check.stdout)
        self.assertEqual(second["styles"]["Y"], first["styles"]["Y"])
        self.assertEqual(second["styles"]["X"], first["styles"]["X"])
        self.assertEqual(old, p.read_bytes())
        extra = paper_palette(["W", "Z"], kind="bar", root=self.root)
        self.assertEqual(extra["styles"]["Z"]["facecolor"], first["styles"]["Z"]["color"])
        self.assertEqual(paper_palette(["Y"], root=self.root)["styles"]["Y"], first["styles"]["Y"])

    def test_preview_and_independent_manuscripts(self):
        a = paper_palette(["A","B"], paper="稿件一", root=self.root, preview=True)
        self.assertFalse(list(self.folder.glob("palette-*")))
        b = paper_palette(["A","B"], paper="稿件二", kind="bar", root=self.root)
        self.assertNotEqual(a["preset"], b["preset"])
        self.assertEqual(a["styles"]["A"]["color"], "#F4690E")
        self.assertEqual(b["styles"]["A"]["facecolor"], "#5586F5")

    def test_constraints_and_invalid_updates(self):
        first = paper_palette(["A", "B"], approved={"A":"#3957B6"}, root=self.root)
        self.assertEqual(first["styles"]["B"]["color"], "#F4690E")
        for kwargs in ({"preset":"Microsoft"}, {"approved":{"A":"#123456"}}, {"paper":"../bad"}):
            with self.assertRaises(ValueError):
                paper_palette(["A"], root=self.root, **kwargs)
        with self.assertRaises(ValueError):
            paper_palette(["A","A"], root=self.root)
        self.assertEqual(paper_palette(["A","B"], root=self.root), first)

    def test_many_series_and_lock(self):
        result = paper_palette(list("ABCDEFG"), root=self.root)
        self.assertTrue(result["faceting_recommended"])
        self.assertNotEqual(result["styles"]["A"], result["styles"]["G"])
        p = self.folder/"palette-main.json"
        baseline = p.read_bytes()
        (self.folder/"palette-main.lock").touch()
        with self.assertRaises(FileExistsError):
            paper_palette(["H"], root=self.root)
        self.assertEqual(baseline, p.read_bytes())
