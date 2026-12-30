"""Break a copy of the real docs.json in different ways and expect the check to notice."""
import copy
import json
import pathlib
import unittest

from check_docs import add_ids, check

DOCS = json.loads((pathlib.Path(__file__).parent / "docs.json").read_text(encoding="utf-8"))


class CheckDocs(unittest.TestCase):
    def setUp(self):
        self.docs = copy.deepcopy(DOCS)
        # First paragraph with several highlights in the letter, which uses plain [[...]] markers.
        doc = next(d for d in self.docs if d["id"] == "garcoa-dezember-2026")
        self.p = doc["paras"][2]

    def assert_error(self, text):
        errors, _ = check(self.docs)
        self.assertTrue(any(text in e for e in errors), errors)

    def test_current_texts_pass(self):
        errors, _ = check(self.docs)  # warnings are allowed
        self.assertEqual(errors, [])

    def test_missing_explanation(self):
        self.p["hl"].pop()
        self.assert_error("has no explanation")

    def test_wrong_number(self):
        self.p["de"] = self.p["de"].replace("[[Weihnachtsstrudel]]", "[[Weihnachtsstrudel|7]]")
        self.assert_error("has no explanation")

    def test_highlight_missing_in_english(self):
        self.p["en"] = self.p["en"].replace("[[Christmas whirl]]", "Christmas whirl")
        self.assert_error("not highlighted in the English text")

    def test_unclosed_marker(self):
        self.p["de"] = self.p["de"].replace("[[Weihnachtsstrudel]]", "[[Weihnachtsstrudel")
        self.assert_error("broken [[...]] marker")

    def test_bad_marker_number(self):
        self.p["de"] = self.p["de"].replace("[[Weihnachtsstrudel]]", "[[Weihnachtsstrudel|x]]")
        self.assert_error("broken [[...]] marker")

    def test_missing_translation(self):
        self.p["en"] = " "
        self.assert_error("no English text")

    def test_shifted_english(self):
        paras = self.docs[0]["paras"]
        english = [p["en"] for p in paras]
        for p, en in zip(paras, english[1:] + [""]):
            p["en"] = en
        self.assert_error("no English text")
        self.assert_error("not highlighted in the English text")

    def test_different_line_count(self):
        self.p["en"] += "\nextra line"
        self.assert_error("line(s)")

    def test_duplicate_id(self):
        self.docs.append(copy.deepcopy(self.docs[0]))
        self.assert_error("used twice")

    def test_missing_phrase_id(self):
        del self.p["hl"][0]["id"]
        self.assert_error("has no id")

    def test_duplicate_phrase_id(self):
        self.p["hl"][0]["id"] = self.p["hl"][1]["id"]
        self.assert_error("used twice in this document")

    def test_add_ids_keeps_existing_ones(self):
        before = [h["id"] for h in self.p["hl"]]
        self.p["hl"].insert(0, {"p": "neu", "m": "new", "n": "note"})  # its position's id is taken
        add_ids(self.docs)
        self.assertEqual([h["id"] for h in self.p["hl"]], ["2-0-2"] + before)

    def test_bad_date(self):
        self.docs[0]["added"] = "30.12.2026"
        self.assert_error("expected a date")

    def test_swapped_explanations_warn(self):
        self.p["hl"][0], self.p["hl"][1] = self.p["hl"][1], self.p["hl"][0]
        errors, warnings = check(self.docs)
        self.assertEqual(errors, [])
        self.assertTrue(any("looks more like" in w for w in warnings), warnings)


if __name__ == "__main__":
    unittest.main()
