#!/usr/bin/env python3
"""Give an Iosevka-built font JetBrains Mono's ligatures and punctuation.

usage: transplant.py BASE.ttf JETBRAINS.ttf OUT.ttf [--family "Signal Mono"] [--config ligatures.toml]

BASE is a Signal Mono NL build (Iosevka ligatures off). JETBRAINS is the
matching-weight static JetBrains Mono TTF. Both are 1000 upm; donor glyphs are
squeezed to the base's cell (600 normal, 540 SemiCondensed).
ligatures.toml lists the characters and text sequences to take from JetBrains.
Each sequence is shaped with JetBrains Mono itself (blank cells plus one wide
glyph in the last cell) and the same layout is rebuilt here as a calt rule.
"""
import argparse
import sys
import tomllib
import warnings
from pathlib import Path

import uharfbuzz as hb

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot

DEFAULT_CONFIG = Path(__file__).resolve().parents[1] / "ligatures.toml"
PREFIX = "jb."


def scale(base_advance, base_cap, jb_advance, jb_cap):
    """x squeezes donor glyphs into the base cell; y matches the base's cap height."""
    return base_advance / jb_advance, base_cap / jb_cap


def copy_glyph(base, jb_set, src, dst, sx, sy, advance):
    """Draw JetBrains glyph src into base glyph dst, scaled into the base's cell."""
    rec = DecomposingRecordingPen(jb_set)
    jb_set[src].draw(rec)
    pen = TTGlyphPen(None)
    rec.replay(TransformPen(pen, (sx, 0, 0, sy, 0, 0)))
    glyph = pen.glyph()
    order = base.getGlyphOrder()
    if dst not in base["glyf"].glyphs:
        order.append(dst)
        base.setGlyphOrder(order)
        base["glyf"].glyphOrder = order
    base["glyf"][dst] = glyph
    glyph.recalcBounds(base["glyf"])
    base["hmtx"][dst] = (advance, getattr(glyph, "xMin", 0))


def _lookup(kind, subtables):
    lk = ot.Lookup()
    lk.LookupType, lk.LookupFlag = kind, 0
    lk.SubTable, lk.SubTableCount = subtables, len(subtables)
    return lk


def ligature_cells(jb, hb_font, seq):
    """Shape seq with JetBrains Mono: per cell None (plain glyph), "space" or a donor glyph name."""
    buf = hb.Buffer()
    buf.add_str(seq)
    buf.guess_segment_properties()
    hb.shape(hb_font, buf, {})
    names = [jb.getGlyphName(i.codepoint) for i in buf.glyph_infos]
    cell = jb["hmtx"][jb.getBestCmap()[ord("a")]][0]
    if len(names) != len(seq) or any(p.x_advance != cell for p in buf.glyph_positions):
        sys.exit(f"ligatures.toml: JetBrains Mono does not shape {seq!r} as {len(seq)} cells of {cell}: {names}")
    cmap, glyf = jb.getBestCmap(), jb["glyf"]
    cells = []
    for ch, name in zip(seq, names):
        if name == cmap.get(ord(ch)):
            cells.append(None)
        elif name == "SPC" or glyf[name].numberOfContours == 0:
            cells.append("space")
        else:
            cells.append(name)
    return cells


def add_calt(base, sequences):
    """Replace the base's calt with one chain rule per sequence ({input glyphs: output glyphs})."""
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
    for ins in sorted(sequences, key=len, reverse=True):  # longest match first
        st = ot.ChainContextSubst()
        st.Format = 3
        st.BacktrackCoverage, st.BacktrackGlyphCount = [], 0
        st.LookAheadCoverage, st.LookAheadGlyphCount = [], 0
        st.InputCoverage = [coverage(g) for g in ins]
        st.InputGlyphCount = len(ins)
        st.SubstLookupRecord = []
        for pos, (a, b) in enumerate(zip(ins, sequences[ins])):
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
    """Swap the base family ("Signal Mono NL") for family in every name that carries it,
    so legacy IDs 1/2 keep Iosevka's per-style grouping (e.g. "Signal Mono Medium")."""
    names = base["name"]
    base_family = names.getDebugName(16) or names.getDebugName(1)
    style = names.getDebugName(17) or names.getDebugName(2) or "Regular"
    ps = family.replace(" ", "") + "-" + style.replace(" ", "")
    for rec in list(names.names):
        if rec.nameID in (1, 3, 4, 16, 18, 21):
            rec.string = rec.toUnicode().replace(base_family, family).replace(base_family.replace(" ", ""), family.replace(" ", ""))
        elif rec.nameID == 6:  # Iosevka writes "Signal-Mono-NL-Italic"; use the usual Family-Style form
            rec.string = ps


def fix_flags(base):
    """fontTools re-encodes Iosevka's overlap flag (0x40) on every point; OTS and
    browsers reject that. Keep the flag on the first point of each glyph only."""
    glyf = base["glyf"]
    for name in base.getGlyphOrder():
        g = glyf[name]
        if g.numberOfContours > 0:
            g.flags = bytearray(f & ~0x40 for f in g.flags)
            g.flags[0] |= 0x40


def transplant(base_path, jb_path, out_path, family, config_path=DEFAULT_CONFIG):
    with open(config_path, "rb") as f:
        config = tomllib.load(f)
    base, jb = TTFont(base_path), TTFont(jb_path)
    if base["head"].unitsPerEm != jb["head"].unitsPerEm:
        sys.exit("base and JetBrains Mono must share unitsPerEm")
    base_cmap, jb_cmap = base.getBestCmap(), jb.getBestCmap()
    advance = base["hmtx"][base_cmap[ord("a")]][0]
    sx, sy = scale(advance, base["OS/2"].sCapHeight, jb["hmtx"][jb_cmap[ord("a")]][0], jb["OS/2"].sCapHeight)
    jb_set = jb.getGlyphSet()
    hb_font = hb.Font(hb.Face(hb.Blob.from_file_path(str(jb_path))))
    for ch in config.get("glyphs", ""):
        copy_glyph(base, jb_set, jb_cmap[ord(ch)], base_cmap[ord(ch)], sx, sy, advance)
    sequences = {}
    for seq in config.get("sequences", []):
        cells = ligature_cells(jb, hb_font, seq)
        if all(c is None for c in cells):
            warnings.warn(f"ligatures.toml: JetBrains Mono has no ligature for {seq!r}; skipped")
            continue
        ins = tuple(base_cmap[ord(ch)] for ch in seq)
        outs = []
        for ch, c in zip(seq, cells):
            if c is None:
                outs.append(base_cmap[ord(ch)])
            elif c == "space":
                outs.append(base_cmap[ord(" ")])
            else:
                if PREFIX + c not in base["glyf"].glyphs:
                    copy_glyph(base, jb_set, c, PREFIX + c, sx, sy, advance)
                outs.append(PREFIX + c)
        sequences[ins] = outs
    add_calt(base, sequences)
    fix_flags(base)
    rename(base, family)
    base.save(out_path)


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("base")
    p.add_argument("jetbrains")
    p.add_argument("out")
    p.add_argument("--family", default="Signal Mono")
    p.add_argument("--config", default=DEFAULT_CONFIG, help="ligatures.toml (default: the repo's)")
    a = p.parse_args()
    transplant(a.base, a.jetbrains, a.out, a.family, a.config)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
