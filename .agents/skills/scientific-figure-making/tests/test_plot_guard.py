"""Scientific regression cases for style edits and figure provenance."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from plot_guard import inspect_plot, panel_mm, style_series
import figure_links


class Plots(unittest.TestCase):
    def tearDown(self):
        plt.close("all")

    def test_style_and_data(self):
        fig, ax = plt.subplots()
        line, = ax.plot([1, 2], label="A")
        scatter = ax.scatter([2, 3], [4, 5], label="B")
        ax.legend()
        before, findings = inspect_plot(fig)
        self.assertFalse(findings)
        line.set_color("red")
        self.assertTrue(any("legend color" in msg for _, msg in inspect_plot(fig, before)[1]))
        ax.legend()
        self.assertFalse(inspect_plot(fig, before)[1])
        scatter.set_offsets([[2, 4], [3, 4]])
        self.assertIn("FAIL", dict(inspect_plot(fig, before)[1]))

    def test_containers(self):
        fig, (a, b, c) = plt.subplots(1, 3)
        bars = a.bar(["X", "Y"], [3, 4])
        err = b.errorbar([1, 2], [3, 4], yerr=0.5, label="E")
        im = c.imshow([[2, 3], [1, 2]])
        fig.colorbar(im, ax=c)
        before, findings = inspect_plot(fig)
        self.assertFalse(findings)
        err.lines[2][0].set_segments([[[1, 0], [1, 1]], [[2, 3], [2, 5]]])
        self.assertTrue(any("misses" in msg for _, msg in inspect_plot(fig)[1]))
        bars[0].set_height(2)
        im.set_data([[4, 3], [1, 2]])
        issues = inspect_plot(fig, before)[1]
        self.assertEqual(sum(s == "FAIL" for s, _ in issues), 3, issues)
        self.assertIn("color range", dict(issues)["WARN"])

    def test_layout_and_stable_names(self):
        fig, axes = plt.subplots(1, 2)
        for i, ax in enumerate(axes):
            for model in (["A", "B"] if not i else ["B", "A"]):
                ax.plot([1, 2], label=model)
            ax.text(0, 1, chr(97+i))
        styles = {"A": {"color": "red"}, "B": {"color": "green"}}
        self.assertEqual(style_series(fig, styles), [])
        self.assertEqual(axes[1].lines[1].get_color(), "red")
        self.assertFalse(inspect_plot(fig)[1])
        self.assertFalse(panel_mm(fig, 170, rows=[[0, 1]], labels="ab", gap_mm=1)[1])
        axes[1].set_position(axes[0].get_position())
        self.assertEqual(len(panel_mm(fig, 170, rows=[[0, 1]], labels="ac", gap_mm=1)[1]), 2)
        with self.assertRaises(ValueError):
            style_series(fig, {"A": {"ydata": [3, 4]}})

    def test_scale(self):
        fig, ax = plt.subplots()
        ax.plot([-1, 2, 4])
        before, _ = inspect_plot(fig)
        ax.set_yscale("log")
        issues = dict(inspect_plot(fig, before)[1])
        self.assertIn("FAIL", issues)
        self.assertIn("log axis", issues["WARN"])


class Files(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        cwd = Path.cwd()
        self.addCleanup(os.chdir, cwd)
        os.chdir(temp.name)

    def test_only_hash_relevant_files_once(self):
        from unittest.mock import patch
        for file in ("table", "a", "b", "large", "unrelated"):
            Path(file).write_text(file)
        figure_links.record("unrelated", ["large"])
        with patch.object(figure_links, "fingerprint", wraps=figure_links.fingerprint) as seen:
            figure_links.record("a", ["table"])
            self.assertEqual(sorted(c.args[0] for c in seen.call_args_list), ["a", "table"])
            figure_links.record("b", ["table"])
            seen.reset_mock()
            self.assertFalse(figure_links.check(figure_links.load(), ["a", "b"]))
            self.assertEqual(sorted(c.args[0] for c in seen.call_args_list), ["a", "b", "table"])
            Path("table").write_text("changed")
            self.assertEqual(set(figure_links.check(figure_links.load(), ["a", "b"])), {"a", "b"})

    def test_chain(self):
        for path in ("table", "script", "panel", "slides", "final", "unrelated"):
            Path(path).write_text(path)
        add = figure_links.record
        add("panel", ["table", "script"])
        add("slides", ["panel"])
        add("final", ["slides"])
        add("unrelated", ["script"])
        with self.assertRaises(ValueError):
            add("panel", ["final"])
        Path("table").write_text("changed")
        self.assertEqual(set(figure_links.check(figure_links.load())), {"panel", "slides", "final"})
        with self.assertRaises(ValueError):
            add("final", ["slides"])
        Path("panel").write_text("new panel")
        add("panel", ["table", "script"])
        self.assertEqual(set(figure_links.check(figure_links.load())), {"slides", "final"})

    def test_tiff_alias_and_effective_resolution(self):
        from PIL import Image
        Path("docs").mkdir()
        Path("docs/02_journal_scouting.md").write_text(
            '| X | fig:{"min_dpi":300,"formats":["tiff"]} | sample | 2026 | photos |')
        for width, expected in ((900, 0), (899, 2)):
            Image.new("RGB", (width, 300)).save("photo.tif")
            run = subprocess.run([sys.executable, "-B", SCRIPTS/"check_figure.py", "photo.tif",
                                  "--width-in", "3", "--height-in", "1", "--strict", "--rule", "X"],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, expected, run.stdout)

    def test_rule(self):
        Path("docs").mkdir()
        Path("docs/02_journal_scouting.md").write_text(
            '| X | fig:{"min_font_pt":8,"max_width_mm":90,"formats":["pdf"]} | fixture | 2026 | plots |')
        fig, ax = plt.subplots(figsize=(3, 2))
        ax.text(.2, .3, "Small", fontsize=7)
        fig.savefig("a.pdf")
        def run(*args):
            return subprocess.run([sys.executable, "-B", SCRIPTS/"check_figure.py", "a.pdf",
                                   "--strict", *args], capture_output=True, text=True)
        self.assertEqual(run("--display-width-in", "3").returncode, 0)
        self.assertIn("below 8", run("--rule", "X", "--display-width-in", "3").stdout)
        self.assertEqual(run("--rule", "X", "--display-width-in", "3").returncode, 2)
        self.assertIn("exceeds rule", run("--rule", "X", "--display-width-in", "4").stdout)
        self.assertEqual(run("--rule", "X", "--min-font-pt", "5").returncode, 2)
