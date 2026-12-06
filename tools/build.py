#!/usr/bin/env python3
"""Build Limen Mono: Iosevka compile -> JetBrains Mono transplant -> release zips.

  tools/build.py all --work-dir .build [--weights Regular,Bold] [--jobs 2] [--ligatures ligatures.toml]
  tools/build.py compile|transplant|package --work-dir .build

compile    clone the pinned Iosevka, build the two NL plans (needs node, npm, ttfautohint)
transplant add JetBrains Mono's ligatures and punctuation to every compiled font; name all fonts
package    write dist zips (LimenMono, LimenMonoTerm, LimenMonoNL; LICENSE and NOTICE in each) and the Homebrew casks
"""
import argparse
import hashlib
import json
import re
import string
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCK = json.loads((ROOT / "tools" / "toolchain.lock.json").read_text())
VERSION = (ROOT / "VERSION").read_text().strip()
PLANS = {"LimenMonoNL": "Limen Mono", "LimenMonoTermNL": "Limen Mono Term"}  # plan -> family after transplant
ALL_WEIGHTS = ["Thin", "ExtraLight", "Light", "Regular", "Medium", "SemiBold", "Bold", "ExtraBold"]
# Regular is drawn at 450, so its JetBrains donor is the variable font instanced at 450.
DONOR_WEIGHT = {"Regular": 450, "Italic": 450}
# Homebrew casks: zip prefix -> (cask token, display name)
CASKS = {"LimenMono": ("font-limen-mono", "Limen Mono"), "LimenMonoTerm": ("font-limen-mono-term", "Limen Mono Term")}
ZIPS = ["LimenMono", "LimenMonoTerm", "LimenMonoNL"]  # each holds its family in both widths
sys.path.insert(0, str(ROOT / "tools"))


def split_style(file_stem):
    """'LimenMonoNL-SemiCondensedBoldItalic' -> ('SemiCondensed', 'BoldItalic'); '' rest = Regular."""
    style = file_stem.split("-", 1)[1]
    width = "SemiCondensed" if style.startswith("SemiCondensed") else ""
    return width, style[len(width):]


def donor_name(file_stem):
    """JetBrains Mono file name for an Iosevka font: the width is dropped, '' means Regular."""
    return f"JetBrainsMono-{split_style(file_stem)[1] or 'Regular'}.ttf"


def instance_donor(variable_path, out_path, wght):
    """Instance a JetBrains Mono variable font at one weight (fontTools, no hand-rolled interpolation)."""
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer

    font = instancer.instantiateVariableFont(TTFont(variable_path), {"wght": wght})
    out_path.parent.mkdir(parents=True, exist_ok=True)
    font.save(out_path)
    return out_path


def zip_fonts(folder, prefix):
    """A zip's fonts: the family and its Condensed twin ('LimenMono-*' does not match 'LimenMonoTerm-*')."""
    return sorted([*folder.glob(f"{prefix}-*.ttf"), *folder.glob(f"{prefix}Condensed-*.ttf")])


def render_cask(template, token, name, zip_path, version):
    """Fill the cask template from the zip itself: its real sha256 and its font files."""
    import transplant

    with zipfile.ZipFile(zip_path) as z:
        fonts = sorted(n for n in z.namelist() if n.endswith(".ttf"))
    return string.Template(template).substitute(
        token=token,
        repo=transplant.REPO,
        name=name,
        version=version,
        zip=zip_path.name.removesuffix(f"-{version}.zip"),
        sha256=hashlib.sha256(zip_path.read_bytes()).hexdigest(),
        fonts="\n".join(f'  font "{n}"' for n in fonts),
    )


def run(cmd, cwd=None):
    print("+", " ".join(map(str, cmd)), flush=True)
    subprocess.run(cmd, cwd=cwd, check=True)


def trimmed_plan(weights):
    """The plan text, keeping only the weights asked for (a smoke build, not a release)."""
    text = (ROOT / "private-build-plans.toml").read_text()
    for w in ALL_WEIGHTS:
        if w not in weights:
            text = re.sub(rf"\[buildPlans\.LimenMonoNL\.weights\.{w}\]\n(?:[^\[\n][^\n]*\n)*\n?", "", text)
    return text


def compile_(work, weights, jobs):
    src = work / "iosevka"
    if not src.exists():
        run(["git", "clone", "--depth", "1", "--branch", LOCK["iosevka"]["tag"], LOCK["iosevka"]["repository"], src])
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=src, text=True).strip()
    if head != LOCK["iosevka"]["commit"]:
        sys.exit(f"Iosevka {LOCK['iosevka']['tag']} is {head}, lock says {LOCK['iosevka']['commit']}")
    (src / "private-build-plans.toml").write_text(trimmed_plan(weights))
    run(["npm", "install"], src)
    run(["npm", "run", "build", "--", *[f"ttf::{p}" for p in PLANS], f"--jCmd={jobs}"], src)


def jetbrains(work):
    """Download the pinned JetBrains Mono release once, verify it, return its ttf folder."""
    dest = work / "jetbrains"
    zip_path = work / "JetBrainsMono.zip"
    if not dest.exists():
        data = urllib.request.urlopen(LOCK["jetbrains_mono"]["url"]).read()
        if hashlib.sha256(data).hexdigest() != LOCK["jetbrains_mono"]["sha256"]:
            sys.exit("JetBrains Mono download does not match the pinned sha256")
        zip_path.write_bytes(data)
        with zipfile.ZipFile(zip_path) as z:
            z.extractall(dest)
    return dest / "fonts" / "ttf"


def transplant_all(work, ligatures):
    """Write every final font into work/fonts as <PostScript name>.ttf: the transplanted
    Limen Mono and Limen Mono Term, and Limen Mono NL renamed (SemiCondensed -&gt; "... Condensed")."""
    import transplant
    from fontTools.ttLib import TTFont

    jb, out = jetbrains(work), work / "fonts"
    out.mkdir(exist_ok=True)
    tmp = out / "tmp.ttf"
    for base in sorted((work / "iosevka" / "dist" / "LimenMonoNL" / "TTF").glob("LimenMonoNL-*.ttf")):
        font = TTFont(base)
        transplant.fix_flags(font)
        ps = transplant.set_names(font, "Limen Mono NL")
        font.save(out / f"{ps}.ttf")
        print("renamed", f"{ps}.ttf", flush=True)
    for plan, family in PLANS.items():
        for base in sorted((work / "iosevka" / "dist" / plan / "TTF").glob(f"{plan}-*.ttf")):
            donor = jb / donor_name(base.stem)
            rest = split_style(base.stem)[1] or "Regular"
            if rest in DONOR_WEIGHT:
                variable = jb.parent / "variable" / ("JetBrainsMono-Italic[wght].ttf" if rest == "Italic" else "JetBrainsMono[wght].ttf")
                donor = work / "jetbrains-instanced" / donor.name
                if not donor.exists():
                    instance_donor(variable, donor, DONOR_WEIGHT[rest])
            ps = transplant.transplant(str(base), str(donor), str(tmp), family, str(ligatures))
            tmp.rename(out / f"{ps}.ttf")
            print("transplanted", f"{ps}.ttf", flush=True)


def package(work):
    dist = work / "dist"
    dist.mkdir(exist_ok=True)
    for prefix in ZIPS:
        name = f"{prefix}-{VERSION}.zip"
        fonts = zip_fonts(work / "fonts", prefix)
        if not fonts:
            sys.exit(f"no fonts for {name}")
        target = dist / name
        if target.exists():
            sys.exit(f"{target} exists; use a fresh work dir")
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
            for doc in ("LICENSE", "NOTICE"):
                z.write(ROOT / doc, doc)
            for f in fonts:
                z.write(f, f.name)
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
        print(f"{target.name}  {len(fonts)} fonts  sha256 {digest}", flush=True)
    template = (ROOT / "packaging" / "homebrew" / "cask.rb.in").read_text()
    for prefix, (token, display) in CASKS.items():
        cask = dist / f"{token}.rb"
        cask.write_text(render_cask(template, token, display, dist / f"{prefix}-{VERSION}.zip", VERSION))
        print("cask", cask.name, flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("op", choices=["compile", "transplant", "package", "all"])
    p.add_argument("--work-dir", required=True, type=Path)
    p.add_argument("--weights", default=",".join(ALL_WEIGHTS), help="comma list; fewer than all is a smoke build")
    p.add_argument("--jobs", type=int, default=2)
    p.add_argument("--ligatures", type=Path, default=ROOT / "ligatures.toml", help="glyphs and sequences taken from JetBrains Mono")
    a = p.parse_args()
    weights = a.weights.split(",")
    unknown = set(weights) - set(ALL_WEIGHTS)
    if unknown:
        sys.exit(f"unknown weights: {sorted(unknown)}")
    work = a.work_dir.resolve()
    work.mkdir(parents=True, exist_ok=True)
    if a.op in ("compile", "all"):
        compile_(work, weights, a.jobs)
    if a.op in ("transplant", "all"):
        transplant_all(work, a.ligatures.resolve())
    if a.op in ("package", "all"):
        package(work)


if __name__ == "__main__":
    main()
