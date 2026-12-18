"""Check the optional CSV preparer on generated inputs only."""
import importlib.util
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[2] / "data/prepare.py"
spec = importlib.util.spec_from_file_location("dataset_preparation", SCRIPT)
prep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prep)


class PreparationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.name = "data/raw/observations.tsv"
        self.source = self.root / self.name
        self.source.parent.mkdir(parents=True)
        self.source.write_bytes(b"\xef\xbb\xbfid\tvalue\tunit\n001\t\tmm\n002\t4\tmm\n")
        self.out = "data/derived/subset.csv"

    def test_read_only_and_explicit_export(self):
        before = self.source.read_bytes()
        stats = prep.prepare(self.root, self.name)
        self.assertEqual(stats["blank_cells"]["value"], 1)
        self.assertFalse((self.root / "data/derived").exists())
        report = prep.prepare(self.root, self.name, self.out, ["value", "id"])
        result = self.root / self.out
        self.assertEqual(result.read_text(encoding="utf-8"), "value,id\n,001\n4,002\n")
        self.assertEqual(report["output_sha256"], prep.fingerprint(result))
        with self.assertRaises(ValueError):
            prep.prepare(self.root, self.name, self.out)
        self.assertEqual(before, self.source.read_bytes())

    def test_bad_input_does_not_publish(self):
        for data in ("a\tb\n1\t2\n3", "a\ta\n1\t2", "a\tb\n"):
            self.source.write_text(data, encoding="utf-8")
            with self.assertRaises(ValueError):
                prep.prepare(self.root, self.name, self.out)
            self.assertFalse((self.root / self.out).exists())

    def test_scope_and_fields(self):
        for dest in ("data/raw/b.csv", "data/derived/../raw/b.csv", "data/restricted/b.csv"):
            with self.assertRaises(ValueError):
                prep.prepare(self.root, self.name, dest)
        with self.assertRaises(ValueError):
            prep.prepare(self.root, self.name, self.out, ["unknown"])
        with self.assertRaises(ValueError):
            prep.prepare(self.root, "data/restricted/private.csv", self.out)
