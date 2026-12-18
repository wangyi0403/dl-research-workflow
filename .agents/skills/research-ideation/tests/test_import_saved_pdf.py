"""Exercise single-file browser imports without a browser, an account or any network."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
HAS_PYPDF = importlib.util.find_spec("pypdf") is not None


def synthetic_pdf(path, title="Synthetic Study", author="Test Author"):
    from pypdf import PdfWriter
    from pypdf.generic import DictionaryObject, NameObject as Key, DecodedStreamObject

    pdf = PdfWriter()
    page = pdf.add_blank_page(300, 300)
    font = DictionaryObject({Key("/Type"): Key("/Font"), Key("/Subtype"): Key("/Type1"),
                             Key("/BaseFont"): Key("/Helvetica")})
    page[Key("/Resources")] = DictionaryObject({Key("/Font"): DictionaryObject({Key("/F1"): font})})
    text = DecodedStreamObject()
    text.set_data((f"BT /F1 10 Tf 20 260 Td ({title}) Tj 0 -15 Td ({author}) Tj "
                   "0 -15 Td (References) Tj 0 -15 Td (Different Title) Tj ET").encode())
    page[Key("/Contents")] = text
    with path.open("wb") as stream:
        pdf.write(stream)


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=os.environ.get("AGENTHUB_TEST_ROOT"))
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name).resolve() / "project"
        self.project.mkdir()
        (self.project / "AGENTS.md").touch()
        (self.project / "skill-manifest.json").write_text("{}", encoding="utf-8")
        self.base = self.project / "literature"
        self.source = self.project.parent / "saved paper.pdf"
        self.args = ["--project", ".", "--source", str(self.source), "--article-url",
                     "https://doi.org/10.0000/synthetic", "--identifier", "10.0000/synthetic",
                     "--title", "Synthetic Study", "--author", "Test Author",
                     "--version", "published", "--filename", "article.pdf"]

    def run_cli(self, *args, reject=False):
        result = subprocess.run([sys.executable, "-B", "-X", "utf8", str(SCRIPTS / "import_saved_pdf.py"),
                                 *self.args, *args], cwd=self.project, capture_output=True, text=True, timeout=15)
        if reject:
            self.assertEqual(result.returncode, 2, result.stdout or result.stderr)
            self.assertFalse(result.stdout)
            return result.stderr
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_rejects_login_pages_and_unsafe_inputs(self):
        self.source.write_bytes(b"<html>Log in</html>")
        self.assertIn("PDF signature", self.run_cli("--confirm-copy", reject=True))
        for name in ("../outside.pdf", "CON.pdf", "name.pdf:note.pdf"):
            self.run_cli("--confirm-copy", "--filename", name, reject=True)
        for url in ("https://example.invalid/item?key=SECRET", "https://example.invalid/#SECRET",
                    "https://user:SECRET@example.invalid/", "https://doi.org/10.0000/other"):
            self.assertNotIn("SECRET", self.run_cli("--confirm-copy", "--article-url", url, reject=True))
        self.assertFalse(self.base.exists())

    @unittest.skipUnless(HAS_PYPDF, "Requires the optional pypdf parser")
    def test_title_block_and_truncation(self):
        synthetic_pdf(self.source)
        self.run_cli("--confirm-copy", "--author", "Someone Else", reject=True)
        self.run_cli("--confirm-copy", "--title", "Different Title", reject=True)
        self.run_cli("--confirm-copy", "--title", "  ", reject=True)
        self.source.write_bytes(self.source.read_bytes()[:-10])
        self.run_cli("--confirm-copy", reject=True)
        self.assertFalse(self.base.exists())

    @unittest.skipUnless(HAS_PYPDF, "Requires the optional pypdf parser")
    def test_preview_scope_digest_reuse_and_conflicts(self):
        synthetic_pdf(self.source)
        data = self.source.read_bytes()
        self.assertEqual(self.run_cli()["action"], "preview")
        self.assertFalse(self.base.exists())
        folder = self.base / "论文一"
        folder.mkdir(parents=True)
        (folder / ".paper-library").touch()
        self.run_cli("--confirm-copy", reject=True)
        self.run_cli("--paper-id", "unknown", "--confirm-copy", reject=True)
        args = ("--paper-id", "论文一", "--confirm-copy")
        self.assertEqual(self.run_cli(*args)["action"], "copied")
        pdf = folder / "article.pdf"
        manifest = folder / "article.provenance.json"
        record = json.loads(manifest.read_text(encoding="utf-8"))
        self.assertEqual(record["sha256"], hashlib.sha256(data).hexdigest())
        self.assertEqual((record["pages"], record["access_status"], record["reading_status"]),
                         (1, "saved-unverified", "not-read"))
        self.assertNotIn(str(self.source), str(record))
        self.assertEqual(self.run_cli(*args)["action"], "reused")
        self.run_cli(*args, "--version", "preprint", reject=True)
        self.assertEqual(pdf.read_bytes(), data)
        self.assertEqual(self.source.read_bytes(), data)
        manifest.write_bytes(b"existing")
        self.run_cli(*args, reject=True)
        self.assertEqual(manifest.read_bytes(), b"existing")
        pdf.write_bytes(b"original")
        self.run_cli(*args, reject=True)
        self.assertEqual(pdf.read_bytes(), b"original")


if __name__ == "__main__":
    unittest.main()
