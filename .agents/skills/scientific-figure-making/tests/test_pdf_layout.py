"""Exercise the exported-PDF check through its CLI."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

try:
    import fitz
except ImportError:
    fitz = None


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_figure.py"


@unittest.skipIf(fitz is None, "PyMuPDF is unavailable")
class PDFLayoutTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(
            prefix="agenthub-pdf-layout-", dir=os.environ.get("AGENTHUB_TEST_ROOT")
        )
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "final.pdf"

    def inspect(self):
        return subprocess.run(
            [sys.executable, "-X", "utf8", "-B", str(SCRIPT), str(self.path),
             "--strict", "--pdf-layout"],
            capture_output=True, text=True, encoding="utf-8", timeout=20,
        )

    def test_clean_rotated_export_has_no_collision(self):
        with fitz.open() as pdf:
            page = pdf.new_page(width=160, height=90)
            page.insert_text((90, 30), "Baseline", fontsize=10)
            page.draw_line((8, 52), (150, 52))
            page.set_rotation(90)
            pdf.save(self.path)
        result = self.inspect()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("Possible ", result.stdout)
        self.assertIn("pdf_layout_pages_checked: [1]", result.stdout)

    def test_overlap_stroke_and_clipping_are_localized(self):
        with fitz.open() as pdf:
            page = pdf.new_page(width=160, height=90)
            page.insert_text((15, 30), "Recall", fontsize=12)
            page.insert_text((24, 30), "Latency", fontsize=12)
            page.draw_line((10, 25), (90, 25))
            page.insert_text((132, 65), "Off canvas", fontsize=12)
            pdf.save(self.path)
        result = self.inspect()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Possible text overlap", result.stdout)
        self.assertIn("Possible stroke through label", result.stdout)
        self.assertIn("Possible clipped label", result.stdout)
        self.assertIn("page 1", result.stdout)

    def test_namespace_import_can_run_the_geometry_check(self):
        with fitz.open() as pdf:
            page = pdf.new_page(width=160, height=90)
            page.insert_text((20, 35), "API check")
            pdf.save(self.path)
        source = (
            "import sys\n"
            "from scripts.check_figure import check_figure\n"
            "issues, info = check_figure(sys.argv[1], pdf_layout=True)\n"
            "assert info['pdf_layout_pages_checked'] == [1], issues\n"
        )
        result = subprocess.run(
            [sys.executable, "-X", "utf8", "-B", "-c", source, str(self.path)],
            cwd=SCRIPT.parents[1], capture_output=True, text=True, encoding="utf-8", timeout=20,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_outlined_content_leaves_an_explicit_coverage_gap(self):
        with fitz.open() as pdf:
            page = pdf.new_page(width=160, height=90)
            page.draw_rect(fitz.Rect(15, 15, 70, 35), fill=(0, 0, 0))
            pdf.save(self.path)
        result = self.inspect()
        self.assertEqual(result.returncode, 3, result.stdout + result.stderr)
        self.assertIn("No inspectable visible text", result.stdout)
