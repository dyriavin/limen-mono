#!/usr/bin/env python3
"""Build Signal Mono: Iosevka compile -> JetBrains Mono transplant -> release zips.

  tools/build.py all --work-dir .build [--weights Regular,Bold] [--jobs 2]
  tools/build.py compile|transplant|package --work-dir .build

compile    clone the pinned Iosevka, build the two NL plans (needs node, npm, ttfautohint)
transplant add JetBrains Mono's ligatures and punctuation to every compiled font
package    write dist zips: SignalMono, SignalMonoTerm, SignalMonoNL
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCK = json.loads((ROOT / "tools" / "toolchain.lock.json").read_text())
VERSION = (ROOT / "VERSION").read_text().strip()
PLANS = {"SignalMonoNL": "Signal Mono", "SignalMonoTermNL": "Signal Mono Term"}  # plan -> family after transplant
ALL_WEIGHTS = ["Thin", "ExtraLight", "Light", "Regular", "Medium", "SemiBold", "Bold", "ExtraBold"]
sys.path.insert(0, str(ROOT / "tools"))


def run(cmd, cwd=None):
    print("+", " ".join(map(str, cmd)), flush=True)
    subprocess.run(cmd, cwd=cwd, check=True)


def trimmed_plan(weights):
    """The plan text, keeping only the weights asked for (a smoke build, not a release)."""
    text = (ROOT / "private-build-plans.toml").read_text()
    for w in ALL_WEIGHTS:
        if w not in weights:
            text = re.sub(rf"\[buildPlans\.SignalMonoNL\.weights\.{w}\]\n(?:[^\[\n][^\n]*\n)*\n?", "", text)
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


def transplant_all(work):
    import transplant

    jb, out = jetbrains(work), work / "signal"
    out.mkdir(exist_ok=True)
    for plan, family in PLANS.items():
        for base in sorted((work / "iosevka" / "dist" / plan / "TTF").glob(f"{plan}-*.ttf")):
            style = base.stem.split("-", 1)[1]  # Regular, Bold, Italic, BoldItalic, ...
            donor = jb / f"JetBrainsMono-{style}.ttf"
            target = out / f"{family.replace(' ', '')}-{style}.ttf"
            transplant.transplant(str(base), str(donor), str(target), family)
            print("transplanted", target.name, flush=True)


def package(work):
    dist = work / "dist"
    dist.mkdir(exist_ok=True)
    sets = {
        f"SignalMono-{VERSION}.zip": sorted((work / "signal").glob("SignalMono-*.ttf")),
        f"SignalMonoTerm-{VERSION}.zip": sorted((work / "signal").glob("SignalMonoTerm-*.ttf")),
        f"SignalMonoNL-{VERSION}.zip": sorted((work / "iosevka" / "dist" / "SignalMonoNL" / "TTF").glob("SignalMonoNL-*.ttf")),
    }
    for name, fonts in sets.items():
        if not fonts:
            sys.exit(f"no fonts for {name}")
        target = dist / name
        if target.exists():
            sys.exit(f"{target} exists; use a fresh work dir")
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
            z.write(ROOT / "LICENSE", "LICENSE")
            for f in fonts:
                z.write(f, f.name)
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
        print(f"{target.name}  {len(fonts)} fonts  sha256 {digest}", flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("op", choices=["compile", "transplant", "package", "all"])
    p.add_argument("--work-dir", required=True, type=Path)
    p.add_argument("--weights", default=",".join(ALL_WEIGHTS), help="comma list; fewer than all is a smoke build")
    p.add_argument("--jobs", type=int, default=2)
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
        transplant_all(work)
    if a.op in ("package", "all"):
        package(work)


if __name__ == "__main__":
    main()
