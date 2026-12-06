"""Unit tests for tools/build.py and the naming in tools/transplant.py: style names, donor mapping,
font names and style bits, zip contents, cask rendering, weight instancing.

No Docker and no built fonts needed; the instancing test skips without JetBrains Mono's variable font
(set SIGNAL_JB_VARIABLE to its JetBrainsMono[wght].ttf).
"""
import hashlib
import os
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import transplant  # noqa: E402

VARIABLE = os.environ.get("SIGNAL_JB_VARIABLE")


class StyleTests(unittest.TestCase):
    def test_split_style(self):
        cases = {
            "SignalMonoNL-Regular": ("", "Regular"),
            "SignalMonoNL-Italic": ("", "Italic"),
            "SignalMonoNL-Bold": ("", "Bold"),
            "SignalMonoNL-SemiCondensed": ("SemiCondensed", ""),
            "SignalMonoNL-SemiCondensedItalic": ("SemiCondensed", "Italic"),
            "SignalMonoTermNL-SemiCondensedBoldItalic": ("SemiCondensed", "BoldItalic"),
            "SignalMonoNL-ExtraLightItalic": ("", "ExtraLightItalic"),
        }
        for stem, expected in cases.items():
            self.assertEqual(build.split_style(stem), expected, stem)

    def test_donor_name(self):
        cases = {
            "SignalMonoNL-Regular": "JetBrainsMono-Regular.ttf",
            "SignalMonoNL-SemiCondensed": "JetBrainsMono-Regular.ttf",
            "SignalMonoNL-Italic": "JetBrainsMono-Italic.ttf",
            "SignalMonoNL-SemiCondensedItalic": "JetBrainsMono-Italic.ttf",
            "SignalMonoNL-SemiCondensedBold": "JetBrainsMono-Bold.ttf",
            "SignalMonoTermNL-SemiCondensedExtraBoldItalic": "JetBrainsMono-ExtraBoldItalic.ttf",
        }
        for stem, expected in cases.items():
            self.assertEqual(build.donor_name(stem), expected, stem)


class NameTests(unittest.TestCase):
    def test_ribbi_styles_share_one_family(self):
        cases = {
            (400, False): ("Regular", 0x40, 0, "SignalMonoTermCondensed-Regular"),
            (400, True): ("Italic", 0x01, 2, "SignalMonoTermCondensed-Italic"),
            (700, False): ("Bold", 0x20, 1, "SignalMonoTermCondensed-Bold"),
            (700, True): ("Bold Italic", 0x21, 3, "SignalMonoTermCondensed-BoldItalic"),
        }
        for (weight, italic), (style, fs, mac, ps) in cases.items():
            names, fs_selection, mac_style = transplant.style_names("Signal Mono Term", weight, italic, 4)
            self.assertEqual((names[1], names[2], names[6]), ("Signal Mono Term Condensed", style, ps))
            self.assertEqual((fs_selection, mac_style), (fs, mac))
            self.assertNotIn(16, names)

    def test_other_weights_get_a_legacy_family_and_typographic_names(self):
        names, fs_selection, mac_style = transplant.style_names("Signal Mono", 200, True, 5)
        self.assertEqual(names, {
            1: "Signal Mono ExtraLight", 2: "Italic", 4: "Signal Mono ExtraLight Italic",
            6: "SignalMono-ExtraLightItalic", 16: "Signal Mono", 17: "ExtraLight Italic",
        })
        self.assertEqual((fs_selection, mac_style), (0x01, 2))
        names, fs_selection, _ = transplant.style_names("Signal Mono NL", 600, False, 4)
        self.assertEqual((names[1], names[2], names[6], names[16], names[17]),
                         ("Signal Mono NL Condensed SemiBold", "Regular", "SignalMonoNLCondensed-SemiBold",
                          "Signal Mono NL Condensed", "SemiBold"))
        self.assertEqual(fs_selection, 0x40)

    def test_zip_takes_the_family_and_its_condensed_twin_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            for n in ("SignalMono-Bold", "SignalMonoCondensed-Bold", "SignalMonoTerm-Bold", "SignalMonoTermCondensed-Bold"):
                (Path(tmp) / f"{n}.ttf").write_bytes(b"")
            got = [p.stem for p in build.zip_fonts(Path(tmp), "SignalMono")]
        self.assertEqual(got, ["SignalMono-Bold", "SignalMonoCondensed-Bold"])


class CaskTests(unittest.TestCase):
    def test_render_cask(self):
        with tempfile.TemporaryDirectory() as tmp:
            zip_path = Path(tmp) / "SignalMono-1.2.3.zip"
            with zipfile.ZipFile(zip_path, "w") as z:
                z.writestr("LICENSE", "x")
                z.writestr("SignalMono-Italic.ttf", "b")
                z.writestr("SignalMono-Bold.ttf", "a")
            template = (ROOT / "packaging" / "homebrew" / "cask.rb.in").read_text()
            text = build.render_cask(template, "font-signal-mono", "Signal Mono", zip_path, "1.2.3")
        self.assertIn('cask "font-signal-mono" do', text)
        self.assertIn('version "1.2.3"', text)
        self.assertIn("/v#{version}/SignalMono-#{version}.zip", text)
        self.assertIn('  font "SignalMono-Bold.ttf"\n  font "SignalMono-Italic.ttf"\nend', text)
        self.assertNotIn("LICENSE", text)
        self.assertNotIn("$", text)

    def test_sha256_is_of_the_zip(self):
        with tempfile.TemporaryDirectory() as tmp:
            zip_path = Path(tmp) / "SignalMonoTerm-0.1.0.zip"
            with zipfile.ZipFile(zip_path, "w") as z:
                z.writestr("SignalMonoTerm-Regular.ttf", "a")
            digest = hashlib.sha256(zip_path.read_bytes()).hexdigest()
            template = (ROOT / "packaging" / "homebrew" / "cask.rb.in").read_text()
            text = build.render_cask(template, "font-signal-mono-term", "Signal Mono Term", zip_path, "0.1.0")
        self.assertIn(f'sha256 "{digest}"', text)
        self.assertIn("SignalMonoTerm-#{version}.zip", text)


@unittest.skipUnless(VARIABLE and Path(VARIABLE).exists(), "SIGNAL_JB_VARIABLE not set")
class InstanceTests(unittest.TestCase):
    def test_instance_at_450(self):
        from fontTools.ttLib import TTFont

        with tempfile.TemporaryDirectory() as tmp:
            out = build.instance_donor(Path(VARIABLE), Path(tmp) / "sub" / "JetBrainsMono-Regular.ttf", 450)
            font = TTFont(out)
        self.assertNotIn("fvar", font)
        self.assertEqual(font["hmtx"]["a"][0], 600)
        self.assertIn("GSUB", font)


if __name__ == "__main__":
    unittest.main()
