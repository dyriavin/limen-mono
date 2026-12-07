"""Unit tests for tools/build.py and the naming in tools/transplant.py: style names, donor mapping,
font names and style bits, zip contents, cask rendering, weight instancing.

No Docker and no built fonts needed; the instancing test skips without JetBrains Mono's variable font
(set LIMEN_JB_VARIABLE to its JetBrainsMono[wght].ttf).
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

VARIABLE = os.environ.get("LIMEN_JB_VARIABLE")


class StyleTests(unittest.TestCase):
    def test_split_style(self):
        cases = {
            "LimenMonoNL-Regular": ("", "Regular"),
            "LimenMonoNL-Italic": ("", "Italic"),
            "LimenMonoNL-Bold": ("", "Bold"),
            "LimenMonoNL-SemiCondensed": ("SemiCondensed", ""),
            "LimenMonoNL-SemiCondensedItalic": ("SemiCondensed", "Italic"),
            "LimenMonoTermNL-SemiCondensedBoldItalic": ("SemiCondensed", "BoldItalic"),
            "LimenMonoNL-ExtraLightItalic": ("", "ExtraLightItalic"),
        }
        for stem, expected in cases.items():
            self.assertEqual(build.split_style(stem), expected, stem)

    def test_donor_name(self):
        cases = {
            "LimenMonoNL-Regular": "JetBrainsMono-Regular.ttf",
            "LimenMonoNL-SemiCondensed": "JetBrainsMono-Regular.ttf",
            "LimenMonoNL-Italic": "JetBrainsMono-Italic.ttf",
            "LimenMonoNL-SemiCondensedItalic": "JetBrainsMono-Italic.ttf",
            "LimenMonoNL-SemiCondensedBold": "JetBrainsMono-Bold.ttf",
            "LimenMonoTermNL-SemiCondensedExtraBoldItalic": "JetBrainsMono-ExtraBoldItalic.ttf",
        }
        for stem, expected in cases.items():
            self.assertEqual(build.donor_name(stem), expected, stem)


class NameTests(unittest.TestCase):
    def test_ribbi_styles_share_one_family(self):
        cases = {
            (400, False): ("Regular", 0x40, 0, "LimenMonoTermCond-Regular"),
            (400, True): ("Italic", 0x01, 2, "LimenMonoTermCond-Italic"),
            (700, False): ("Bold", 0x20, 1, "LimenMonoTermCond-Bold"),
            (700, True): ("Bold Italic", 0x21, 3, "LimenMonoTermCond-BoldItalic"),
        }
        for (weight, italic), (style, fs, mac, ps) in cases.items():
            names, fs_selection, mac_style = transplant.style_names("Limen Mono Term", weight, italic, 4)
            self.assertEqual((names[1], names[2], names[6]), ("Limen Mono Term Cond", style, ps))
            self.assertEqual((fs_selection, mac_style), (fs, mac))
            self.assertNotIn(16, names)

    def test_other_weights_get_a_legacy_family_and_typographic_names(self):
        names, fs_selection, mac_style = transplant.style_names("Limen Mono", 200, True, 5)
        self.assertEqual(names, {
            1: "Limen Mono ExtraLight", 2: "Italic", 4: "Limen Mono ExtraLight Italic",
            6: "LimenMono-ExtraLightItalic", 16: "Limen Mono", 17: "ExtraLight Italic",
        })
        self.assertEqual((fs_selection, mac_style), (0x01, 2))
        names, fs_selection, _ = transplant.style_names("Limen Mono NL", 600, False, 4)
        self.assertEqual((names[1], names[2], names[6], names[16], names[17]),
                         ("Limen Mono NL Cond SemiBold", "Regular", "LimenMonoNLCond-SemiBold",
                          "Limen Mono NL Cond", "SemiBold"))
        self.assertEqual(fs_selection, 0x40)

    def test_nl_description_has_no_ligatures(self):
        from fontTools.fontBuilder import FontBuilder

        fb = FontBuilder(1000)
        fb.setupGlyphOrder([".notdef"])
        fb.setupNameTable({})
        fb.setupHorizontalMetrics({".notdef": (600, 0)})
        fb.setupCharacterMap({})
        fb.setupOS2(usWeightClass=400, usWidthClass=5)
        fb.setupHead()
        for family, ligatures in (("Limen Mono NL", False), ("Limen Mono", True), ("Limen Mono NF", True)):
            transplant.set_names(fb.font, family)
            self.assertEqual("JetBrains" in fb.font["name"].getDebugName(10), ligatures, family)
            self.assertEqual("Nerd Fonts" in fb.font["name"].getDebugName(0), family.endswith(" NF"), family)

    def test_every_legacy_family_fits_31_chars(self):
        longest = max((transplant.style_names(f, w, i, wd)[0][1] for f in ("Limen Mono", "Limen Mono Term", "Limen Mono NL", "Limen Mono NF")
                       for w in transplant.WEIGHTS for i in (False, True) for wd in (4, 5)), key=len)
        self.assertEqual(longest, "Limen Mono Term Cond ExtraLight")
        self.assertLessEqual(len(longest), 31)

    def test_zip_takes_the_family_and_its_condensed_twin_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            for n in ("LimenMono-Bold", "LimenMonoCond-Bold", "LimenMonoTerm-Bold", "LimenMonoTermCond-Bold",
                      "LimenMonoNF-Bold", "LimenMonoNFCond-Bold"):
                (Path(tmp) / f"{n}.ttf").write_bytes(b"")
            got = {p: [f.stem for f in build.zip_fonts(Path(tmp), p)] for p in ("LimenMono", "LimenMonoTerm", "LimenMonoNF")}
        self.assertEqual(got, {
            "LimenMono": ["LimenMono-Bold", "LimenMonoCond-Bold"],
            "LimenMonoTerm": ["LimenMonoTerm-Bold", "LimenMonoTermCond-Bold"],
            "LimenMonoNF": ["LimenMonoNF-Bold", "LimenMonoNFCond-Bold"],
        })

    def test_nerd_font_names(self):
        names, fs_selection, _ = transplant.style_names("Limen Mono NF", 200, False, 4)
        self.assertEqual((names[1], names[6], names[16]),
                         ("Limen Mono NF Cond ExtraLight", "LimenMonoNFCond-ExtraLight", "Limen Mono NF Cond"))
        names, fs_selection, mac_style = transplant.style_names("Limen Mono NF", 700, True, 5)
        self.assertEqual((names[1], names[2], names[6], fs_selection, mac_style),
                         ("Limen Mono NF", "Bold Italic", "LimenMonoNF-BoldItalic", 0x21, 3))


class NerdTests(unittest.TestCase):
    def test_patcher_is_pinned_by_digest(self):
        cmd = build.patcher_cmd(Path("/a"), Path("/b"), 4)
        image = next(c for c in cmd if c.startswith("nerdfonts/patcher@"))
        self.assertRegex(image, r"@sha256:[0-9a-f]{64}$")
        self.assertIn("PN=4", cmd)
        self.assertIn("--complete", cmd)
        self.assertNotIn("--mono", cmd)
        self.assertIn("/a:/in", cmd)  # writable: the patcher fixes head flags through its input

    def test_nerd_zip_has_its_own_notice(self):
        text = build.NOTICES["LimenMonoNF"].read_text()
        for credit in ("Iosevka", "JetBrains Mono", "Nerd Fonts", "Font Awesome", "Material Design Icons", "Codicons",
                       "Pomicons", "Weather Icons", "Apache License", "CC BY 4.0", "Permission is hereby granted"):
            self.assertIn(credit, text)
        self.assertEqual(build.CASKS["LimenMonoNF"], ("font-limen-mono-nerd-font", "Limen Mono NF"))


class CaskTests(unittest.TestCase):
    def test_render_cask(self):
        with tempfile.TemporaryDirectory() as tmp:
            zip_path = Path(tmp) / "LimenMono-1.2.3.zip"
            with zipfile.ZipFile(zip_path, "w") as z:
                z.writestr("LICENSE", "x")
                z.writestr("LimenMono-Italic.ttf", "b")
                z.writestr("LimenMono-Bold.ttf", "a")
            template = (ROOT / "packaging" / "homebrew" / "cask.rb.in").read_text()
            text = build.render_cask(template, "font-limen-mono", "Limen Mono", zip_path, "1.2.3")
        self.assertIn('cask "font-limen-mono" do', text)
        self.assertIn('version "1.2.3"', text)
        self.assertIn(f'homepage "https://github.com/{transplant.REPO}"', text)
        self.assertIn("/v#{version}/LimenMono-#{version}.zip", text)
        self.assertIn('  font "LimenMono-Bold.ttf"\n  font "LimenMono-Italic.ttf"\nend', text)
        self.assertNotIn("LICENSE", text)
        self.assertNotIn("$", text)

    def test_sha256_is_of_the_zip(self):
        with tempfile.TemporaryDirectory() as tmp:
            zip_path = Path(tmp) / "LimenMonoTerm-0.1.0.zip"
            with zipfile.ZipFile(zip_path, "w") as z:
                z.writestr("LimenMonoTerm-Regular.ttf", "a")
            digest = hashlib.sha256(zip_path.read_bytes()).hexdigest()
            template = (ROOT / "packaging" / "homebrew" / "cask.rb.in").read_text()
            text = build.render_cask(template, "font-limen-mono-term", "Limen Mono Term", zip_path, "0.1.0")
        self.assertIn(f'sha256 "{digest}"', text)
        self.assertIn("LimenMonoTerm-#{version}.zip", text)


@unittest.skipUnless(VARIABLE and Path(VARIABLE).exists(), "LIMEN_JB_VARIABLE not set")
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
