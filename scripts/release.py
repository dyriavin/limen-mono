#!/usr/bin/env python3
"""Next version and changelog section from Conventional Commits since the last tag (stdlib only).

  scripts/release.py                     print release=, version=, tag=, last_tag= (key=value, for $GITHUB_OUTPUT)
  scripts/release.py --write             also write VERSION and prepend the section to CHANGELOG.md
  scripts/release.py --notes notes.md    also write the section alone (the GitHub Release body)

Bumps: feat -> minor; fix/perf/refactor -> patch; "type!:" or a "BREAKING CHANGE" footer -> major,
but minor while the version is 0.x. docs/chore/ci/test/style/build and non-conventional subjects
release nothing. With no v* tag yet, VERSION itself is the first release (it was never published),
so the first releasable commit ships VERSION unchanged.

Releases are tag-only: the release job commits VERSION and CHANGELOG.md on a detached commit and
pushes only its tag, so the default branch is never pushed. That tag is not an ancestor of the
branch, hence the highest v* tag (not git describe) and the changelog read from that tag.
"""
import argparse
import datetime
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADER = re.compile(r"^(?P<type>[a-z]+)(?:\([^)]*\))?(?P<bang>!)?: (?P<desc>.+)$")
MINOR, PATCH = {"feat"}, {"fix", "perf", "refactor"}
GROUPS = [("breaking", "Breaking changes"), ("feat", "Features"), ("fix", "Fixes"), ("perf", "Performance"), ("refactor", "Refactoring")]


def parse(subject, body=""):
    """(type, breaking, description) of a commit, or None when it is not a Conventional Commit."""
    m = HEADER.match(subject.strip())
    if not m:
        return None
    breaking = bool(m["bang"]) or bool(re.search(r"^BREAKING[ -]CHANGE: ", body, re.M))
    return m["type"], breaking, m["desc"]


def bump(version, commits):
    """Next version for these (subject, body) commits, or None when nothing releasable."""
    parsed = [p for p in (parse(s, b) for s, b in commits) if p]
    major, minor, patch = map(int, version.split("."))
    if any(br for _, br, _ in parsed):
        return f"{major + 1}.0.0" if major else f"0.{minor + 1}.0"
    if any(t in MINOR for t, _, _ in parsed):
        return f"{major}.{minor + 1}.0"
    if any(t in PATCH for t, _, _ in parsed):
        return f"{major}.{minor}.{patch + 1}"
    return None


def section(version, date, commits):
    """Keep-a-Changelog-style section, subjects grouped by type, oldest first."""
    groups = {key: [] for key, _ in GROUPS}
    for s, b in commits:
        p = parse(s, b)
        if not p:
            continue
        t, breaking, desc = p
        if breaking:
            groups["breaking"].append(desc)
        elif t in groups:
            groups[t].append(desc)
    out = [f"## [{version}] - {date}"]
    for key, title in GROUPS:
        if groups[key]:
            out += ["", f"### {title}", ""] + [f"- {d}" for d in groups[key]]
    return "\n".join(out) + "\n"


def prepend(changelog, sec):
    """Insert the section above the newest one (or at the end of the seed)."""
    lines = changelog.splitlines(keepends=True)
    at = next((i for i, l in enumerate(lines) if l.startswith("## ")), len(lines))
    head = "".join(lines[:at]).rstrip("\n") + "\n\n"
    return head + sec + ("\n" + "".join(lines[at:]) if at < len(lines) else "")


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout


def last_tag():
    tags = git("tag", "--list", "v*", "--sort=-v:refname").split()
    return tags[0] if tags else None


def commits_since(tag):
    """(subject, body) pairs, oldest first, merges skipped."""
    log = git("log", "--no-merges", "--reverse", "--format=%s%x1f%b%x1e", f"{tag}..HEAD" if tag else "HEAD")
    return [tuple(c.strip("\n").split("\x1f", 1)) for c in log.split("\x1e") if c.strip()]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--write", action="store_true", help="write VERSION and prepend CHANGELOG.md")
    p.add_argument("--notes", type=Path, help="write the changelog section here")
    a = p.parse_args()
    tag = last_tag()
    commits = commits_since(tag)
    if tag:
        version = bump(tag[1:], commits)
    else:
        version = (ROOT / "VERSION").read_text().strip() if bump("0.0.0", commits) else None
    print(f"release={'true' if version else 'false'}")
    print(f"version={version or ''}")
    print(f"tag={'v' + version if version else ''}")
    print(f"last_tag={tag or ''}")
    if not version:
        return
    sec = section(version, datetime.date.today().isoformat(), commits)
    if a.notes:
        a.notes.write_text(sec)
    if a.write:
        (ROOT / "VERSION").write_text(version + "\n")
        base = git("show", f"{tag}:CHANGELOG.md") if tag else (ROOT / "CHANGELOG.md").read_text()
        (ROOT / "CHANGELOG.md").write_text(prepend(base, sec))


if __name__ == "__main__":
    main()
