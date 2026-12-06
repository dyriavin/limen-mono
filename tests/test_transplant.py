"""Shaping and sanitizer checks for tools/transplant.py.

Needs two fonts: SIGNAL_BASE (a Signal Mono NL Regular TTF from the Iosevka build)
and SIGNAL_JB (JetBrains Mono Regular TTF of the same weight).
"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import uharfbuzz as hb

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import transplant  # noqa: E402

BASE, JB = os.environ.get("SIGNAL_BASE"), os.environ.get("SIGNAL_JB")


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
        from fontTools.ttLib import TTFont

        names = TTFont(self.out)["name"]
        self.assertEqual(names.getDebugName(1), "Signal Mono")
        self.assertTrue(names.getDebugName(6).startswith("SignalMono-"))


if __name__ == "__main__":
    unittest.main()
