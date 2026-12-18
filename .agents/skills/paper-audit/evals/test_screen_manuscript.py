"""Exercise screening on small documents, preserving original bytes."""
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import screen_manuscript as ms


class ScreenTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.clean = self.root / "paper.md"

    def word(self, name, body, comments=False):
        dest = self.root / name
        with ZipFile(dest, "w") as z:
            z.writestr("word/document.xml",
                       '<w:document xmlns:w="' + ms.W[1:-1] + '"><w:body>' + body + '</w:body></w:document>')
            if comments:
                z.writestr("word/comments.xml", "<comments/>")
        return dest

    def test_skipped_does_not_look_clean(self):
        for text in ("A [1]\nWorks used\n[1] A", "A\nReferences\n[1] X", "A\nReferences\n"):
            self.clean.write_text(text, encoding="utf-8")
            self.assertEqual(ms.screen(self.clean)["citations"]["status"], "NOT_CHECKED")

    def test_numeric_both_directions_and_after_bibliography(self):
        self.clean.write_text("X [1–3]\n# References\n[1] A\n[2] B\n[4] C\n[5] D\n## Appendix\nY [4]",
                              encoding="utf-8")
        result = ms.screen(self.clean)["citations"]
        self.assertEqual(result["unmatched_citations"], {"3": [1]})
        self.assertEqual(result["possibly_uncited"], {"5": [6]})
        self.assertEqual(result["status"], "REVIEW")

    def test_duplicates_and_malformed_range(self):
        self.clean.write_text("X [1] [8-2]\n参考文献\n[1] A\n[1] B", encoding="utf-8")
        result = ms.screen(self.clean)["citations"]
        self.assertEqual(result["ambiguous_entries"], {"1": [3, 4]})
        self.assertEqual(result["unparsed_locations"], [1])

    def test_simple_author_year_and_missing_source(self):
        self.clean.write_text("Smith (2021) agrees (Zhu et al., 2022; Tan, 2023a).\nReferences\n"
                              "Smith, A. (2021). First.\nZhu, S. (2022). Other.", encoding="utf-8")
        result = ms.screen(self.clean)["citations"]
        self.assertEqual(result["unmatched_citations"], {"tan 2023a": [1]})
        self.assertEqual(result["possibly_uncited"], {})

    def test_tracked_insertions_deletions_and_reply(self):
        suffix = ("<w:p><w:r><w:t>References</w:t></w:r></w:p>"
                  "<w:p><w:r><w:t>[1] A</w:t></w:r></w:p>")
        clean = self.word("clean.docx", "<w:p><w:r><w:t>Recall was 92% [1].</w:t></w:r></w:p>" + suffix)
        tracked = self.word("source.docx",
                            "<w:p><w:del><w:r><w:delText>81% [3]</w:delText></w:r></w:del>"
                            "<w:ins><w:r><w:t>Recall was 92% [1].</w:t></w:r></w:ins></w:p>" + suffix, True)
        response = self.root / "reply.md"
        response.write_text('Revised: "Recall was 92% [1]."\n修改后正文：召回率为 91%。', encoding="utf-8")
        original = [x.read_bytes() for x in (clean, tracked, response)]
        result = ms.screen(clean, tracked, response)
        self.assertEqual(result["comparison"]["status"], "SCREENED")
        self.assertEqual(result["tracked"]["tracked_elements"], 2)
        self.assertEqual(result["needs_review"], ["reply_excerpts"])
        self.assertEqual([q["found"] for q in result["reply_excerpts"]["excerpts"]], [True, False])
        self.assertEqual(original, [x.read_bytes() for x in (clean, tracked, response)])

    def test_author_ambiguity_and_unsupported_citations(self):
        self.clean.write_text("Lee and Jones (2023). Smith (2020).\nReferences\n"
                              "Jones, C. (2023). Another.\nSmith, A. (2020). Study.", encoding="utf-8")
        result = ms.screen(self.clean)["citations"]
        self.assertIn(1, result["unparsed_locations"])
        self.assertIn("jones 2023", result["possibly_uncited"])
        self.clean.write_text("See [1] (2020–2024).\nUse [@Lee2023] and `a[2]`.\n"
                              "```py\nb[2]\n```\nReferences\n[1] A\n[2] B", encoding="utf-8")
        result = ms.screen(self.clean)["citations"]
        self.assertEqual(result["unparsed_locations"], [2])
        self.assertIn("2", result["possibly_uncited"])

    def test_linked_numbers_need_explicit_review(self):
        self.clean.write_text("X [1] [2](#ref2)\nReferences\n[1] A", encoding="utf-8")
        self.assertIn("citations", ms.screen(self.clean)["needs_review"])

    def test_missing_track_and_bold_multiline_reply(self):
        body = "<w:p><w:r><w:t>Correct [1].</w:t></w:r></w:p>"
        a = self.word("a.docx", body)
        b = self.word("b.docx", body)
        self.clean.write_text("Revised: Correct [1].\n**Revised text**:\nCorrect [1].\nWrong number.", encoding="utf-8")
        result = ms.screen(a, b, self.clean)
        self.assertIn("no_tracked_elements", result["needs_review"])
        self.assertEqual([q["found"] for q in result["reply_excerpts"]["excerpts"]], [True, False])

    def test_different_number_comments_and_unmarked_reply(self):
        def make(value):
            return f"<w:p><w:r><w:t>Level {value} [1]</w:t></w:r></w:p>"
        clean = self.word("clean.docx", make(1), True)
        tracked = self.word("tracked.docx", make(2))
        self.clean.write_text("All issues resolved.", encoding="utf-8")
        result = ms.screen(clean, tracked, self.clean)
        self.assertIn("clean_markup", result["needs_review"])
        self.assertEqual(result["comparison"]["different_locations"], [{"clean": [1], "tracked": [1]}])
        self.assertEqual(result["reply_excerpts"]["status"], "NOT_CHECKED")
        with self.assertRaises(ValueError):
            ms.screen(clean, clean)


if __name__ == "__main__":
    unittest.main()
