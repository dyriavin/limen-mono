#!/usr/bin/env python3
"""Check every built font: names, style bits and the browser sanitizer (ots).

usage: check_fonts.py FONT_DIR [ZIP ...]

For each .ttf: ID6 is the file name, names and fsSelection/macStyle match transplant.style_names
for the font's own weight, slope and width; PostScript names and (ID1, ID2) pairs are unique;
ots accepts the file. Limen Mono NF fonts also: fixed pitch, advances 0 / one cell / two cells only, "->" still
one ligature over two cells, and the Powerline and Nerd Fonts icons present at one cell.
Each ZIP must hold LICENSE, NOTICE and 32 fonts. Exit 1 on any failure.
Legacy family names (ID1) over 31 characters fail: old Windows apps cut them, and cut names can collide.
"""
import subprocess
import sys
import zipfile
from pathlib import Path

from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from transplant import style_names  # noqa: E402

FAMILIES = ("Limen Mono", "Limen Mono Term", "Limen Mono NL", "Limen Mono NF")
ICONS = (0xE0B0, 0xE0B6, 0xF113, 0xE725, 0xF07C)  # powerline arrow and round cap, github, git branch, folder


def check_nerd(font, path):
    """What the Nerd Fonts patch could break: monospace, the cell, the ligatures; and that the icons arrived."""
    import uharfbuzz as hb

    cmap, hmtx = font.getBestCmap(), font["hmtx"]
    cell = hmtx[cmap[ord("a")]][0]
    errors = [] if font["post"].isFixedPitch else ["post.isFixedPitch is 0"]
    odd = {w for w, _ in hmtx.metrics.values()} - {0, cell, 2 * cell}
    if odd:
        errors.append(f"advances {sorted(odd)} besides 0, {cell}, {2 * cell}")
    missing = [f"U+{cp:04X}" for cp in ICONS if cp not in cmap or hmtx[cmap[cp]][0] != cell]
    if missing:
        errors.append(f"icons missing or not one cell: {missing}")
    buf = hb.Buffer()
    buf.add_str("->")
    buf.guess_segment_properties()
    hb.shape(hb.Font(hb.Face(hb.Blob.from_file_path(str(path)))), buf, {})
    names = [font.getGlyphName(i.codepoint) for i in buf.glyph_infos]
    if [p.x_advance for p in buf.glyph_positions] != [cell, cell] or names == [cmap[ord("-")], cmap[ord(">")]]:
        errors.append(f"'->' shapes as {names}, not one ligature over two cells")
    return errors


def check_font(path):
    font = TTFont(path)
    os2, names = font["OS/2"], font["name"]
    got = {i: names.getDebugName(i) for i in (1, 2, 4, 6, 16, 17)}
    family = (got[16] or got[1]).removesuffix(" Cond")  # style_names adds it back from usWidthClass
    want, fs_sel, mac = style_names(family, os2.usWeightClass, bool(os2.fsSelection & 1), os2.usWidthClass)
    errors = [f"ID{i} {got[i]!r} != {want.get(i)!r}" for i in got if got[i] != want.get(i)]
    if family not in FAMILIES:
        errors.append(f"unknown family {family!r}")
    if got[6] != path.stem:
        errors.append(f"ID6 {got[6]!r} != file name")
    if os2.fsSelection & 0x61 != fs_sel or font["head"].macStyle & 3 != mac:
        errors.append(f"fsSelection {os2.fsSelection:#x} / macStyle {font['head'].macStyle} != {fs_sel:#x} / {mac}")
    if family == "Limen Mono NF":
        errors += check_nerd(font, path)
    r = subprocess.run([sys.executable, "-m", "ots", str(path)], capture_output=True, text=True)
    if "sanitized successfully" not in r.stdout + r.stderr:
        errors.append("ots: " + (r.stdout + r.stderr).strip())
    return got, errors


def main():
    fonts = sorted(Path(sys.argv[1]).glob("*.ttf"))
    failed, seen_ps, seen_pair = 0, set(), set()
    for path in fonts:
        got, errors = check_font(path)
        pair = (got[1], got[2])
        if got[6] in seen_ps or pair in seen_pair:
            errors.append(f"duplicate PostScript name or (ID1, ID2) {pair}")
        seen_ps.add(got[6])
        seen_pair.add(pair)
        if len(got[1]) > 31:
            errors.append(f"ID1 is {len(got[1])} chars, over 31")
        print(f"{'FAIL' if errors else 'ok  '} {path.name}: {got[16] or got[1]!r} / {got[17] or got[2]!r}, "
              f"legacy {got[1]!r} / {got[2]!r}")
        for e in errors:
            print("     ", e)
        failed += bool(errors)
    for z in sys.argv[2:]:
        members = zipfile.ZipFile(z).namelist()
        ttf = [m for m in members if m.endswith(".ttf")]
        ok = {"LICENSE", "NOTICE"} <= set(members) and len(ttf) == 32
        print(f"{'ok  ' if ok else 'FAIL'} {Path(z).name}: {len(ttf)} fonts, {sorted(set(members) - set(ttf))}")
        failed += not ok
    print(f"{len(fonts)} fonts, {failed} failed")
    sys.exit(1 if failed or not fonts else 0)


if __name__ == "__main__":
    main()
