import shutil
import tempfile
import unittest
from pathlib import Path

from coptic_hyphenation import Hyphenator
from coptic_hyphenation.generate import LEVELS, MARKS, guard_marks, run_patgen
from coptic_hyphenation.reference import is_word_char
from coptic_hyphenation.liang import Patterns, parse_pattern

CASES = Path(__file__).with_name("cases.txt")


class Matcher(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(("ⲃⲗ", [0, 2, 0]), parse_pattern("ⲃ2ⲗ"))
        self.assertEqual((".ⲙ̀", [0, 0, 0, 2]), parse_pattern(".ⲙ̀2"))

    def test_highest_value_wins_and_odd_breaks(self):
        p = Patterns(["ⲁ1ⲃ", "ⲁ2ⲃⲁ."])
        self.assertEqual("ⲁ-ⲃⲁ-ⲃ", p.hyphenate("ⲁⲃⲁⲃ"))
        self.assertEqual("ⲁ-ⲃⲁⲃⲁ", p.hyphenate("ⲁⲃⲁⲃⲁ"))

    def test_no_break_before_a_mark_in_any_word(self):
        guarded = Patterns(guard_marks(["ⲛ1"], []))
        self.assertEqual("ϩⲁⲛ-̀ϫⲉⲃⲥ", Patterns(["ⲛ1"]).hyphenate("ϩⲁⲛ̀ϫⲉⲃⲥ"))
        self.assertEqual("ϩⲁⲛ̀ϫⲉⲃⲥ", guarded.hyphenate("ϩⲁⲛ̀ϫⲉⲃⲥ"))
        for mark in MARKS:
            with self.subTest(mark=hex(ord(mark))):
                self.assertEqual([2, 4], Patterns(["ⲛ1"]).word_breaks("ⲁⲛ" + mark + "ⲛⲁ"))
                self.assertEqual([4], guarded.word_breaks("ⲁⲛ" + mark + "ⲛⲁ"))

    def test_a_learned_pattern_on_a_mark_is_merged_into_its_guard(self):
        guarded = guard_marks(["ⲛ1", "̀1"], [])
        self.assertIn("8̀1", guarded)
        letters = [parse_pattern(p)[0] for p in guarded]
        self.assertEqual(len(letters), len(set(letters)))
        self.assertEqual([3, 4], Patterns(guarded).word_breaks("ⲁⲛ̀ⲛⲁ"))

    def test_a_learned_9_cannot_be_guarded(self):
        with self.assertRaises(SystemExit):
            guard_marks(["ⲁ9ⲃ"], [])

    def test_minimums_are_in_code_points(self):
        p = Patterns(["1ⲃ"], left=2, right=2)
        self.assertEqual("ⲁⲃⲁ-ⲃⲁ", p.hyphenate("ⲁⲃⲁⲃⲁ"))


@unittest.skipUnless(shutil.which("patgen"), "patgen is not installed")
class Generated(unittest.TestCase):
    def test_patterns_learned_from_the_cases_give_the_same_breaks(self):
        h = Hyphenator()
        lines = [line for line in CASES.read_text(encoding="utf-8").splitlines() if line.strip() and not line.startswith("#")]
        words = {"".join(ch for ch in token if is_word_char(ch)).lower() for line in lines for token in line.split()}
        entries = {w: h.word_breaks(w) for w in sorted(words)}
        with tempfile.TemporaryDirectory() as tmp:
            patterns = Patterns(guard_marks(run_patgen(entries, LEVELS, Path(tmp)), entries))
        for word, breaks in entries.items():
            with self.subTest(word=word):
                self.assertEqual(breaks, patterns.word_breaks(word))


if __name__ == "__main__":
    unittest.main()
