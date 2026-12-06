#!/usr/bin/env python3
"""Give an Iosevka-built font JetBrains Mono's ligatures and punctuation.

usage: transplant.py BASE.ttf JETBRAINS.ttf OUT.ttf [--family "Signal Mono"]

BASE is a Signal Mono NL build (Iosevka ligatures off). JETBRAINS is the
matching-weight static JetBrains Mono TTF. Both are 1000 upm and 600 wide.
JetBrains draws a ligature as blank cells plus one wide glyph in the last
cell; the same layout is rebuilt here as a calt rule per sequence.
"""
import argparse
import re
import sys

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot

# Plain punctuation redrawn from JetBrains Mono.
SINGLE = ["exclam", "dollar", "plus", "semicolon", "grave", "braceleft", "braceright"]

# Input glyphs -> glyphs per cell. "jb:" marks a wide JetBrains ligature glyph.
SEQUENCES = {
    ("hyphen", "greater"): ["space", "jb:hyphen_greater.liga"],
    ("equal", "greater"): ["space", "jb:equal_greater.liga"],
    ("equal", "equal", "greater"): ["space", "space", "jb:equal_equal_greater.liga"],
    ("hyphen", "hyphen", "greater"): ["space", "space", "jb:hyphen_hyphen_greater.liga"],
    ("hyphen", "hyphen", "hyphen", "greater"): ["space", "space", "jb:hyphen_hyphen_hyphen.liga", "greater"],
    ("exclam", "equal"): ["space", "jb:exclam_equal.liga"],
    ("exclam", "equal", "equal"): ["space", "space", "jb:exclam_equal_equal.liga"],
    ("exclam", "exclam"): ["space", "jb:exclam_exclam.liga"],
    ("equal", "equal"): ["space", "jb:equal_equal.liga"],
    ("equal", "equal", "equal"): ["space", "space", "jb:equal_equal_equal.liga"],
}
PREFIX = "jb."


def copy_glyph(base, jb_set, src, dst, sy):
    """Draw JetBrains glyph src into base glyph dst, y-scaled to the base's cap height."""
    rec = DecomposingRecordingPen(jb_set)
    jb_set[src].draw(rec)
    pen = TTGlyphPen(None)
    rec.replay(TransformPen(pen, (1, 0, 0, sy, 0, 0)))
    glyph = pen.glyph()
    order = base.getGlyphOrder()
    if dst not in base["glyf"].glyphs:
        order.append(dst)
        base.setGlyphOrder(order)
        base["glyf"].glyphOrder = order
    base["glyf"][dst] = glyph
    glyph.recalcBounds(base["glyf"])
    base["hmtx"][dst] = (600, getattr(glyph, "xMin", 0))


def _lookup(kind, subtables):
    lk = ot.Lookup()
    lk.LookupType, lk.LookupFlag = kind, 0
    lk.SubTable, lk.SubTableCount = subtables, len(subtables)
    return lk


def add_calt(base):
    """Replace the base's calt with one chain rule per sequence."""
    gsub = base["GSUB"].table
    lookups = gsub.LookupList

    def add(lk):
        lookups.Lookup.append(lk)
        lookups.LookupCount = len(lookups.Lookup)
        return lookups.LookupCount - 1

    def coverage(glyph):
        c = ot.Coverage()
        c.glyphs = [glyph]
        return c

    cache = {}

    def single(a, b):
        if (a, b) not in cache:
            st = ot.SingleSubst()
            st.mapping = {a: b}
            cache[(a, b)] = add(_lookup(1, [st]))
        return cache[(a, b)]

    subtables = []
    for ins in sorted(SEQUENCES, key=len, reverse=True):  # longest match first
        st = ot.ChainContextSubst()
        st.Format = 3
        st.BacktrackCoverage, st.BacktrackGlyphCount = [], 0
        st.LookAheadCoverage, st.LookAheadGlyphCount = [], 0
        st.InputCoverage = [coverage(g) for g in ins]
        st.InputGlyphCount = len(ins)
        st.SubstLookupRecord = []
        for pos, (a, out) in enumerate(zip(ins, SEQUENCES[ins])):
            b = PREFIX + out[3:] if out.startswith("jb:") else out
            if a != b:
                rec = ot.SubstLookupRecord()
                rec.SequenceIndex, rec.LookupListIndex = pos, single(a, b)
                st.SubstLookupRecord.append(rec)
        st.SubstCount = len(st.SubstLookupRecord)
        subtables.append(st)
    chain = add(_lookup(6, subtables))

    records = [fr for fr in gsub.FeatureList.FeatureRecord if fr.FeatureTag == "calt"]
    if not records:  # an NL build may carry no calt at all: create one and hook it into every language system
        feature = ot.Feature()
        feature.FeatureParams = None
        feature.LookupListIndex, feature.LookupCount = [], 0
        fr = ot.FeatureRecord()
        fr.FeatureTag, fr.Feature = "calt", feature
        gsub.FeatureList.FeatureRecord.append(fr)
        gsub.FeatureList.FeatureCount = len(gsub.FeatureList.FeatureRecord)
        index = gsub.FeatureList.FeatureCount - 1
        for script in gsub.ScriptList.ScriptRecord:
            systems = [script.Script.DefaultLangSys] if script.Script.DefaultLangSys else []
            systems += [r.LangSys for r in script.Script.LangSysRecord]
            for ls in systems:
                ls.FeatureIndex.append(index)
                ls.FeatureCount = len(ls.FeatureIndex)
        records = [fr]
    for fr in records:
        fr.Feature.LookupListIndex, fr.Feature.LookupCount = [chain], 1


def rename(base, family):
    """Set family/full/PostScript names; the style (Regular, Bold Italic, ...) is kept."""
    names = base["name"]
    style = (names.getDebugName(17) or names.getDebugName(2) or "Regular")
    ps = family.replace(" ", "") + "-" + style.replace(" ", "")
    version = names.getDebugName(5) or ""
    for rec in list(names.names):
        if rec.nameID in (1, 16, 21):
            rec.string = family
        elif rec.nameID in (4, 18):
            rec.string = f"{family} {style}"
        elif rec.nameID == 6:
            rec.string = ps
        elif rec.nameID == 3:
            rec.string = f"{version};{ps}"


def fix_flags(base):
    """fontTools re-encodes Iosevka's overlap flag (0x40) on every point; OTS and
    browsers reject that. Keep the flag on the first point of each glyph only."""
    glyf = base["glyf"]
    for name in base.getGlyphOrder():
        g = glyf[name]
        if g.numberOfContours > 0:
            g.flags = bytearray(f & ~0x40 for f in g.flags)
            g.flags[0] |= 0x40


def transplant(base_path, jb_path, out_path, family):
    base, jb = TTFont(base_path), TTFont(jb_path)
    if base["head"].unitsPerEm != jb["head"].unitsPerEm or base["hmtx"]["a"][0] != jb["hmtx"]["a"][0]:
        sys.exit("base and JetBrains Mono must share unitsPerEm and cell width")
    sy = base["OS/2"].sCapHeight / jb["OS/2"].sCapHeight  # JetBrains caps are taller
    jb_set = jb.getGlyphSet()
    for name in SINGLE:
        copy_glyph(base, jb_set, name, name, sy)
    for out in {o for outs in SEQUENCES.values() for o in outs if o.startswith("jb:")}:
        copy_glyph(base, jb_set, out[3:], PREFIX + out[3:], sy)
    add_calt(base)
    fix_flags(base)
    rename(base, family)
    base.save(out_path)


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("base")
    p.add_argument("jetbrains")
    p.add_argument("out")
    p.add_argument("--family", default="Signal Mono")
    a = p.parse_args()
    transplant(a.base, a.jetbrains, a.out, a.family)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
