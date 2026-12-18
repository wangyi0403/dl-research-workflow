"""Exercise figure checks and actual LaTeX float placement with synthetic data."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

try:
    import fitz
except ImportError:
    fitz = None

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


@unittest.skipUnless(fitz, "PDF checks need PyMuPDF")
class FigureTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=os.environ.get("AGENTHUB_TEST_ROOT"))
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "results/figures").mkdir(parents=True)
        self.plot = self.root / "results/figures/plot.pdf"
        with fitz.open() as doc:
            page = doc.new_page(width=432, height=144)
            page.insert_text((24, 24), "Synthetic observations", fontsize=12)
            page.draw_line((24, 120), (408, 120), width=0.6)
            page.draw_circle((36, 20), 3, fill=(1, 0, 0), color=None)
            doc.save(self.plot)

    def run_cli(self, name, *args, status=0):
        result = subprocess.run([sys.executable, "-B", "-X", "utf8", SCRIPTS / name, *args], cwd=self.root,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", timeout=120)
        self.assertEqual(result.returncode, status, result.stdout)
        return result.stdout

    def test_placement(self):
        args = ("check_figure.py", self.plot, "--strict", "--display-width-in")
        report = self.run_cli(*args, "3")
        for message in ("6.00 pt", "0.300 pt", "data marker", "font_pt_counts", "thin strokes"):
            self.assertIn(message, report)
        for report in [self.run_cli(*args, "6"),
                       self.run_cli(*args, "3", "--min-font-pt", "6", "--min-stroke-pt", "0.3")]:
            self.assertNotIn("below", report)
        self.run_cli(*args, "nan", status=2)
        self.run_cli(*args, "3", "--width-in", "3", "--height-in", "1", status=2)

    def test_missing_text_and_collisions(self):
        with fitz.open() as doc:
            page = doc.new_page()
            page.insert_text((70, 50), "Target")
            page.insert_text((72, 52), "Wrong")
            page.draw_line((40, 46), (140, 46))
            doc.new_page()
            doc.save(self.root / "mixed.pdf")
        report = self.run_cli("check_figure.py", "mixed.pdf", "--pdf-layout", "--strict", status=3)
        for phrase in ("text overlap", "stroke through", "pages [2]"):
            self.assertIn(phrase, report)

    @unittest.skipUnless(shutil.which("latexmk") and shutil.which("pdflatex"), "Needs TeX Live")
    def test_physical_pages_and_isolation(self):
        paper = self.root / "paper"
        paper.mkdir()
        (paper / "main.tex").write_text(r"""\documentclass[twocolumn]{article}
\usepackage{graphicx}
\begin{document}
\pagenumbering{roman}Front matter.\clearpage\pagenumbering{arabic}
\input{body}
\end{document}
""")
        body = paper / "body.tex"
        body.write_text(r"""% \label{fig:case}
\begin{figure}[t]
\centering
\includegraphics[width=\linewidth]{../results/figures/plot.pdf}
\caption{Synthetic observations.}\label{fig:case}
\end{figure}
See Figure~\ref{fig:case}.
""")
        def snapshot():
            return {f: hashlib.sha256(f.read_bytes()).digest() for folder in (paper, self.plot.parent)
                    for f in folder.rglob("*") if f.is_file()}
        before = snapshot()
        args = ("preview_figure.py", self.plot, "--source", "body.tex", "--label")
        report = self.run_cli(*args, "fig:case", "--span", "both")
        self.assertIn("single | page 2/", report)
        self.assertIn("double | page 3/", report)
        self.assertEqual(len(list(self.root.glob("tmp/*/comparison.png"))), 1)
        self.assertNotIn("undefined", report)
        self.run_cli(*args, "fig:missing", status=1)
        self.run_cli(*args, "fig:case", "--source", "../body.tex", status=2)
        self.assertEqual(snapshot(), before)
        self.assertFalse(list(self.root.glob("tmp/*/work-*")))


if __name__ == "__main__":
    unittest.main()
