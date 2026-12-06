"""Shaping and sanitizer checks for tools/transplant.py.

Needs two fonts: SIGNAL_BASE (a Signal Mono NL Regular TTF from the Iosevka build)
and SIGNAL_JB (JetBrains Mono Regular TTF of the same weight). Optional
SIGNAL_BASE_BOLD (a Signal Mono NL Bold TTF) for the per-weight naming check.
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

BASE, JB = os.environ.get("SIGNAL_BASE"), os.environ.get("SIGNAL_JB")
BASE_BOLD = os.environ.get("SIGNAL_BASE_BOLD")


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


@unittest.skipUnless(BASE and JB, "set SIGNAL_BASE and SIGNAL_JB to the Regular TTFs")
class TransplantTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        cls.out = os.path.join(cls.dir.name, "out.ttf")
        transplant.transplant(BASE, JB, cls.out, "Signal Mono")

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
        for text in ("=> -> ==> --> ---> !! != !== == ===", "$x = 1; {} `a` + b"):
            self.assertTrue(all(adv == 600 for _, adv in shape(self.out, text)), text)

    def test_unlisted_text_is_untouched(self):
        self.assertEqual([g for g, _ in shape(self.out, "a-b")], ["a", "hyphen", "b"])

    def test_browser_sanitizer_accepts_it(self):
        r = subprocess.run([sys.executable, "-m", "ots", self.out], capture_output=True, text=True)
        self.assertIn("sanitized successfully", r.stdout + r.stderr)

    def test_names(self):
        font = TTFont(self.out)
        names = font["name"]
        self.assertEqual(names.getDebugName(1), "Signal Mono" + (" Condensed" if font["OS/2"].usWidthClass < 5 else ""))
        self.assertEqual(names.getDebugName(2), "Regular")
        self.assertIsNone(names.getDebugName(16))
        self.assertEqual(font["OS/2"].fsSelection & 0x61, 0x40)
        self.assertNotIn("Iosevka", names.getDebugName(10))

    @unittest.skipUnless(BASE_BOLD, "set SIGNAL_BASE_BOLD to a Signal Mono NL Bold TTF")
    def test_bold_keeps_its_style_names(self):
        out = os.path.join(self.dir.name, "bold.ttf")
        transplant.transplant(BASE_BOLD, JB, out, "Signal Mono")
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
        transplant.transplant(BASE, JB, out, "Signal Mono", self.config(["->", "<=", "|>"]))
        for text in ("<=", "|>"):
            cells = shape(out, "a " + text)
            self.assertEqual([g for g, _ in cells[:3]], ["a", "space", "space"], text)
            self.assertTrue(cells[-1][0].startswith("jb."), cells)

    def test_sequence_without_ligature_is_skipped(self):
        out = os.path.join(self.dir.name, "skip.ttf")
        with self.assertWarns(UserWarning):
            transplant.transplant(BASE, JB, out, "Signal Mono", self.config(["->", "ab"]))
        self.assertEqual([g for g, _ in shape(out, "ab")], ["a", "b"])
        self.assertEqual(shape(out, "->")[-1][0], "jb.hyphen_greater.liga")


if __name__ == "__main__":
    unittest.main()
