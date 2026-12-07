"""Shaping and sanitizer checks for tools/transplant.py.

Needs two fonts: LIMEN_BASE (a Limen Mono NL Regular TTF from the Iosevka build)
and LIMEN_JB (JetBrains Mono Regular TTF of the same weight). Optional
LIMEN_BASE_BOLD (a Limen Mono NL Bold TTF) for the per-weight naming check.
"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import transplant  # noqa: E402

BASE, JB = os.environ.get("LIMEN_BASE"), os.environ.get("LIMEN_JB")
BASE_BOLD = os.environ.get("LIMEN_BASE_BOLD")


class ScaleTest(unittest.TestCase):
    def test_condensed_cell_squeezes_x_only(self):
        self.assertEqual(transplant.scale(540, 700, 600, 730), (0.9, 700 / 730))
        self.assertEqual(transplant.scale(600, 730, 600, 730), (1.0, 1.0))


def shape(path, text):
    font = hb.Font(hb.Face(hb.Blob.from_file_path(path)))
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {})
    return [(font.glyph_to_string(i.codepoint), p.x_advance) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]


@unittest.skipUnless(BASE and JB, "set LIMEN_BASE and LIMEN_JB to the Regular TTFs")
class TransplantTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        cls.out = os.path.join(cls.dir.name, "out.ttf")
        transplant.transplant(BASE, JB, cls.out, "Limen Mono")

    @classmethod
    def tearDownClass(cls):
        cls.dir.cleanup()

    def test_arrow_is_blank_cells_then_one_wide_glyph(self):
        self.assertEqual(shape(self.out, "->"), [("space", 600), ("jb.hyphen_greater.liga", 600)])
        self.assertEqual(shape(self.out, "===")[:2], [("space", 600), ("space", 600)])

    def test_longest_sequence_wins(self):
        self.assertEqual(shape(self.out, "!==")[-1][0], "jb.exclam_equal_equal.liga")
        self.assertEqual(shape(self.out, "--->")[-2][0], "jb.hyphen_hyphen_hyphen.liga")

    def test_every_cell_stays_600_wide(self):
        import tomllib

        sequences = tomllib.loads(transplant.DEFAULT_CONFIG.read_text())["sequences"]
        for text in (" ".join(sequences), "$x = 1; {} `a` + b"):
            self.assertTrue(all(adv == 600 for _, adv in shape(self.out, text)), text)
        for seq in sequences:  # every listed sequence joins: blank cells, then one JetBrains glyph
            cells = shape(self.out, seq)
            self.assertTrue(cells[-1][0].startswith("jb.") and all(g == "space" for g, _ in cells[:-1]), (seq, cells))

    def test_overlapping_sequences_take_the_longest(self):
        cases = {">>=": "jb.greater_greater_equal.liga", ">=": "jb.greater_equal.liga",
                 "<=>": "jb.less_equal_greater.liga", "<=": "jb.less_equal.liga",
                 "-->": "jb.hyphen_hyphen_greater.liga", "--": "jb.hyphen_hyphen.liga", "<!--": "jb.less_exclam_hyphen_hyphen.liga",
                 "<<=": "jb.less_less_equal.liga", "::=": "jb.colon_colon_equal.liga", "...": "jb.period_period_period.liga"}
        for text, last in cases.items():
            self.assertEqual(shape(self.out, "a" + text + "b")[-2][0], last, text)

    def test_nothing_joins_inside_a_longer_run(self):
        for text in ("====", "!!!", "////", "----", "#####"):
            self.assertFalse(any(g.startswith("jb.") for g, _ in shape(self.out, text)), text)
        self.assertEqual([g for g, _ in shape(self.out, "a <- b")], ["a", "space", "space", "jb.less_hyphen.liga", "space", "b"])

    def test_unlisted_text_is_untouched(self):
        self.assertEqual([g for g, _ in shape(self.out, "a-b")], ["a", "hyphen", "b"])

    def test_browser_sanitizer_accepts_it(self):
        r = subprocess.run([sys.executable, "-m", "ots", self.out], capture_output=True, text=True)
        self.assertIn("sanitized successfully", r.stdout + r.stderr)

    def test_names(self):
        font = TTFont(self.out)
        names = font["name"]
        self.assertEqual(names.getDebugName(1), "Limen Mono" + (" Cond" if font["OS/2"].usWidthClass < 5 else ""))
        self.assertEqual(names.getDebugName(2), "Regular")
        self.assertIsNone(names.getDebugName(16))
        self.assertEqual(font["OS/2"].fsSelection & 0x61, 0x40)
        self.assertTrue(names.getDebugName(10).startswith("Limen Mono:"))

    @unittest.skipUnless(BASE_BOLD, "set LIMEN_BASE_BOLD to a Limen Mono NL Bold TTF")
    def test_bold_keeps_its_style_names(self):
        out = os.path.join(self.dir.name, "bold.ttf")
        transplant.transplant(BASE_BOLD, JB, out, "Limen Mono")
        after = TTFont(out)
        self.assertEqual(after["name"].getDebugName(2), "Bold")
        self.assertTrue(after["name"].getDebugName(6).endswith("-Bold"))
        self.assertEqual((after["OS/2"].fsSelection & 0x61, after["head"].macStyle & 3), (0x20, 1))

    def config(self, sequences):
        path = os.path.join(self.dir.name, "lig.toml")
        Path(path).write_text(f'glyphs = "!"\nsequences = {sequences!r}\n'.replace("'", '"'))
        return path

    def test_extra_sequences_from_config(self):
        out = os.path.join(self.dir.name, "extra.ttf")
        transplant.transplant(BASE, JB, out, "Limen Mono", self.config(["->", "<=", "|>"]))
        for text in ("<=", "|>"):
            cells = shape(out, "a " + text)
            self.assertEqual([g for g, _ in cells[:3]], ["a", "space", "space"], text)
            self.assertTrue(cells[-1][0].startswith("jb."), cells)

    def test_sequence_without_ligature_is_skipped(self):
        out = os.path.join(self.dir.name, "skip.ttf")
        with self.assertWarns(UserWarning):
            transplant.transplant(BASE, JB, out, "Limen Mono", self.config(["->", "ab"]))
        self.assertEqual([g for g, _ in shape(out, "ab")], ["a", "b"])
        self.assertEqual(shape(out, "->")[-1][0], "jb.hyphen_greater.liga")


if __name__ == "__main__":
    unittest.main()
