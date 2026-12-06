# Build and release

`tools/build.py` is the whole pipeline. It runs Iosevka's own build, then adds JetBrains Mono's glyphs, then zips.
Exact tool versions live in `tools/toolchain.lock.json`: Iosevka tag and commit, JetBrains Mono release and sha256, Node 20.20.0, ttfautohint 1.8.4.

## Prerequisites

Node 20 with npm, ttfautohint, Git, Python 3.11 or newer.

```sh
python -m venv .venv && .venv/bin/pip install -r tools/requirements.txt
.venv/bin/python tools/build.py all --work-dir .build        # all eight weights, slow
.venv/bin/python tools/build.py all --work-dir .build --weights Regular   # smoke build
```

A work directory must be new for `package`. On a Mac without ttfautohint, run the same commands in a Linux container.

## Build operations

| Step | Does |
|---|---|
| `compile` | clones Iosevka at the locked tag, checks the commit, copies `private-build-plans.toml`, runs `npm install` and `npm run build -- ttf::SignalMonoNL ttf::SignalMonoTermNL` |
| `transplant` | for each compiled font, `tools/transplant.py` takes the same-weight JetBrains Mono (downloaded once, sha256 checked) and writes the Signal Mono / Signal Mono Term font |
| `package` | writes `SignalMono-<version>.zip`, `SignalMonoTerm-…`, `SignalMonoNL-…` into `<work-dir>/dist` with the licence, and prints each sha256 |

## What the transplant does

JetBrains Mono draws a ligature as blank cells plus one wide glyph in the last cell. `transplant.py` copies those glyphs (and `! $ + ; \` { }`), scales them vertically to Iosevka's cap height (690/730), and adds one chained `calt` rule per sequence, longest first. Iosevka's own ligatures are switched off in the plans, so nothing competes. Add sequences in `SEQUENCES` in `tools/transplant.py`.

## Tests

```sh
.venv/bin/pip install -r tests/requirements.txt
SIGNAL_BASE=<SignalMonoNL-Regular.ttf> SIGNAL_JB=<JetBrainsMono-Regular.ttf> .venv/bin/python -m unittest discover -s tests -v
```

Checks the shaped output (blank cells then the wide glyph, every cell 600 wide, longest match wins), the names, and that Chrome's font sanitizer (`ots`) accepts the file. Skipped when the two variables are unset.

## Release

1. Bump `VERSION`, tag `vX.Y.Z`. `.github/workflows/build.yml` builds all weights and attaches the three zips.
2. Fonts install through casks in a tap repo, `dyriavin/homebrew-tap`: copy `packaging/homebrew/font-signal-mono.rb` and `font-signal-mono-term.rb` into its `Casks/` folder, fill `version` and `sha256` from the build output.
3. `brew install --cask dyriavin/tap/font-signal-mono`.

A submission to Homebrew's core cask repo needs a notable public project; not attempted.

## Verified

A smoke build (Regular and Italic, Docker, Node 20, Debian bookworm) ran end to end: compile, transplant, package. The transplanted fonts pass the sanitizer and the tests. Not yet run: the full eight-weight build, the GitHub workflow, the tap.

## Known limits

- One width (600). JetBrains Mono has no semi-condensed donor.
- Only the listed sequences get JetBrains' shapes.
- Italic uses JetBrains' italic outlines on Iosevka's italic angle (11.8° against 9°).
