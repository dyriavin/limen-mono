"""Subset the built Limen Mono fonts (and Inter) to woff2 for the site, and write site/facts.json.

usage: python site/subset.py [FONTS_DIR]   (default .build/fonts, where tools/build.py writes them)
needs: pip install fonttools brotli uharfbuzz   (a scratch venv; not part of tools/requirements.txt)
INTER: path to InterVariable.ttf (default ~/Library/Fonts/InterVariable.ttf), roman only.

Every ligature sequence in ligatures.toml is shaped with HarfBuzz in the full font and in the subset;
the script stops if any subset shapes differently, so the site never shows a broken ligature.
"""
import io
import json
import os
import sys
import tomllib
from pathlib import Path

import uharfbuzz as hb
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / ".build" / "fonts")
OUT = ROOT / "site" / "fonts"
INTER = Path(os.environ.get("INTER", Path.home() / "Library/Fonts/InterVariable.ttf"))
WEIGHTS = ["Thin", "ExtraLight", "Light", "Regular", "Medium", "SemiBold", "Bold", "ExtraBold"]
# Basic Latin, Latin-1, Latin Extended-A/B, Cyrillic, punctuation, currency, letterlike, arrows,
# maths operators, box drawing, block elements, geometric shapes, check marks, Powerline
MONO_RANGES = "0020-007E,00A0-024F,0400-04FF,2000-206F,20A0-20BF,2100-214F,2190-21FF,2200-22FF,2500-25FF,2713,2717,E0A0-E0B3"
INTER_RANGES = "0020-007E,00A0-024F,0400-04FF,2000-206F,20A0-20BF,2122,2190-2193,2212"

LIG = tomllib.loads((ROOT / "ligatures.toml").read_text())


def stems():
    for width in ("", "Cond"):
        for w in WEIGHTS:
            for italic in (False, True):
                style = ("" if w == "Regular" and italic else w) + ("Italic" if italic else "")
                yield f"LimenMono{width}-{style}"
    yield "LimenMonoNL-Regular"  # the plain side of the single-glyph comparison
    for width in ("", "Cond"):  # the terminal scene: only the weights its toggle offers
        for w in ("Light", "Regular", "Medium", "Bold"):
            yield f"LimenMonoTerm{width}-{w}"


def shape(data, text):
    font = hb.Font(hb.Face(data))
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"calt": True})
    order = TTFont(io.BytesIO(data)).getGlyphOrder()
    return [order[i.codepoint] for i in buf.glyph_infos]


def make(src, ranges, features, check):
    opts = subset.Options()
    opts.layout_features = features
    opts.hinting = False
    opts.desubroutinize = True
    opts.name_IDs = ["*"]
    opts.notdef_outline = True
    opts.glyph_names = check  # the shaping check compares glyph names
    font = TTFont(src)
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=subset.parse_unicodes(ranges))
    sub.subset(font)
    if "fvar" in font and any(a.axisTag == "opsz" for a in font["fvar"].axes):
        font = instancer.instantiateVariableFont(font, {"opsz": 16})  # Inter: body size only, keep wght
    raw = io.BytesIO()
    font.save(raw)
    if check:
        full = Path(src).read_bytes()
        for seq in LIG["sequences"] + list(LIG["glyphs"]):
            a, b = shape(full, seq), shape(raw.getvalue(), seq)
            assert a == b, f"{src.name}: {seq!r} shapes as {b} in the subset, {a} in the font"
    font.flavor = "woff2"
    out = io.BytesIO()
    font.save(out)
    return out.getvalue()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    total = 0
    css = ['/* Written by site/subset.py. "Web" family names, so an installed copy can never stand in. */']
    for stem in stems():
        data = make(SRC / f"{stem}.ttf", MONO_RANGES, ["*"], check=True)
        (OUT / f"{stem}.woff2").write_bytes(data)
        total += len(data)
        print(f"{stem}.woff2 {len(data) / 1024:.1f} KiB")
        family, style = stem.split("-")
        weight = next(w for w in WEIGHTS if style.startswith(w)) if style not in ("Italic",) else "Regular"
        css.append(
            '@font-face{font-family:"%s";src:url("fonts/%s.woff2") format("woff2");font-weight:%d;font-style:%s;font-stretch:%s;font-display:swap}'
            % ({"NL": "Limen Mono NL Web", "Term": "Limen Mono Term Web"}.get(family.removeprefix("LimenMono").removesuffix("Cond"), "Limen Mono Web"), stem, (WEIGHTS.index(weight) + 1) * 100,
               "italic" if style.endswith("Italic") else "normal", "90%" if family.endswith("Cond") else "100%"))
    inter = make(INTER, INTER_RANGES, ["kern", "liga", "calt", "ccmp", "locl", "mark", "mkmk", "case", "tnum"], check=False)
    (OUT / "InterVariable.woff2").write_bytes(inter)
    total += len(inter)
    print(f"InterVariable.woff2 {len(inter) / 1024:.1f} KiB; total {total / 1024:.0f} KiB")
    css.append('@font-face{font-family:"Inter Web";src:url("fonts/InterVariable.woff2") format("woff2");font-weight:100 900;font-display:swap}')
    (ROOT / "site" / "fonts.css").write_text("\n".join(css) + "\n")

    # facts the page states, read from the real files
    reg, cond, ita = (TTFont(SRC / f) for f in ("LimenMono-Regular.ttf", "LimenMonoCond-Regular.ttf", "LimenMono-Italic.ttf"))
    cell = lambda f: f["hmtx"][f.getBestCmap()[ord("0")]][0]
    facts = {
        "version": reg["name"].getDebugName(5).removeprefix("Version ").split(";")[0],
        "glyphs": reg["maxp"].numGlyphs,
        "upm": reg["head"].unitsPerEm,
        "capHeight": reg["OS/2"].sCapHeight,
        "xHeight": reg["OS/2"].sxHeight,
        "cell": cell(reg),
        "cellCond": cell(cond),
        "italicAngle": ita["post"].italicAngle,
        "ligatures": LIG,
    }
    (ROOT / "site" / "facts.json").write_text(json.dumps(facts, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps({k: v for k, v in facts.items() if k != "ligatures"}))


if __name__ == "__main__":
    main()
