# Build and release

`tools/build.py` is the whole pipeline (`tools/check_fonts.py` checks its output). It runs Iosevka's own build, then adds JetBrains Mono's glyphs (as listed in `ligatures.toml`), then zips and writes the Homebrew casks.
Exact tool versions live in `tools/toolchain.lock.json`: Iosevka tag and commit, JetBrains Mono release and sha256, Node 20.20.0, ttfautohint 1.8.4.

## Prerequisites

Node 20 with npm, ttfautohint, Git, Python 3.11 or newer.

```sh
python -m venv .venv && .venv/bin/pip install -r tools/requirements.txt
.venv/bin/python tools/build.py all --work-dir .build        # all eight weights, slow
.venv/bin/python tools/build.py all --work-dir .build --weights Regular   # smoke build
.venv/bin/python tools/build.py all --work-dir .build --ligatures ligatures.toml   # the default config, named explicitly
```

A work directory must be new for `package`. On a Mac without ttfautohint, run the same commands in a Linux container.

## Build operations

| Step | Does |
|---|---|
| `compile` | clones Iosevka at the locked tag, checks the commit, copies `private-build-plans.toml`, runs `npm install` and `npm run build -- ttf::SignalMonoNL ttf::SignalMonoTermNL`; each plan builds both widths (Normal 600, SemiCondensed 540), so eight weights give 32 fonts per plan |
| `transplant` | for each compiled font, `tools/transplant.py` takes the same-weight JetBrains Mono (downloaded once, sha256 checked) and writes the Signal Mono / Signal Mono Term font, using the glyphs and sequences in `--ligatures` (default `ligatures.toml`). A SemiCondensed font uses the same donor as its Normal twin; the donor glyphs are squeezed to the 540 cell. Regular is drawn at weight 450 (see the plan), so its donor is JetBrains Mono's variable font instanced at 450 with fontTools. Every final font, Signal Mono NL included, is named here (see [Font names](#font-names)) and written to `<work-dir>/signal/<PostScript name>.ttf` |
| `package` | writes `SignalMono-<version>.zip`, `SignalMonoTerm-…`, `SignalMonoNL-…` into `<work-dir>/dist`, each with both widths of its family (32 fonts), `LICENSE` and `NOTICE`, prints each sha256, and renders the casks `dist/font-signal-mono.rb` and `dist/font-signal-mono-term.rb` from `packaging/homebrew/cask.rb.in` (the zip's real sha256 and font list filled in) |

## Font names

Each width is its own family, so a terminal can name the family and need no style setting:

| Width (usWidthClass) | Families |
|---|---|
| Normal, 600 (5) | Signal Mono · Signal Mono Term · Signal Mono NL |
| SemiCondensed, 540 (4) | Signal Mono Condensed · Signal Mono Term Condensed · Signal Mono NL Condensed |

The 540 cut is called "Condensed" in names and keeps usWidthClass 4 (SemiCondensed), which is what it is (90% of Normal).
`transplant.style_names` sets the names from each font's own weight, slope and width:

- Regular, Italic, Bold, Bold Italic are one RIBBI family: name ID 1 is the family, ID 2 the style, no IDs 16/17.
- Other weights: ID 1 is `<family> <Weight>` with ID 2 `Regular` or `Italic`; IDs 16/17 hold the family and `<Weight> [Italic]`.
- ID 6 and the file name: `SignalMonoTermCondensed-BoldItalic`, `SignalMono-Regular`, `SignalMonoNL-LightItalic`.
- fsSelection REGULAR when ID 2 is `Regular`, BOLD and macStyle bold only for Bold, ITALIC and macStyle italic for italics. usWeightClass is 100-800; Regular is 400 though drawn at 450.
- ID 0, 5, 8-11 carry the Signal Mono copyright line, `Version <VERSION>`, and credits; ID 13/14 keep the OFL text and URL.

`tools/check_fonts.py <work-dir>/signal [<work-dir>/dist/*.zip]` checks all of this and runs `ots` on every font. ID 1 is longer than 31 characters for some Condensed weights (e.g. `Signal Mono Term Condensed ExtraLight`); it prints a warning, since old Windows apps cut such names.

## What the transplant does

JetBrains Mono draws a ligature as blank cells plus one wide glyph in the last cell. `transplant.py` copies those glyphs (and the single characters in `glyphs`), scales them vertically to Iosevka's cap height (690/730) and horizontally to the cell (1.0 for 600, 0.9 for 540), and adds one chained `calt` rule per sequence, longest first. Iosevka's own ligatures are switched off in the plans, so nothing competes.

## ligatures.toml

```toml
glyphs = "!$+;`{}"
sequences = ["->", "=>", "==>", "-->", "--->", "!=", "!==", "!!", "==", "==="]
```

- `glyphs`: a string of single characters whose Iosevka drawing is replaced by JetBrains Mono's.
- `sequences`: text sequences that become JetBrains Mono ligatures. `transplant.py` shapes each one with JetBrains Mono (uharfbuzz) and takes whatever it produces, so any sequence JetBrains Mono ligates works. A sequence it does not ligate gets no rule and a warning.

To add `<=` and `|>`, append them to `sequences` and rebuild:

```sh
.venv/bin/python tools/build.py all --work-dir .build --ligatures ligatures.toml
```

`transplant.py` alone: `transplant.py BASE JB OUT --family "Signal Mono" [--config ligatures.toml]`.

## Tests

```sh
.venv/bin/pip install -r tests/requirements.txt
.venv/bin/python -m unittest discover -s tests -p 'test_build.py' -v      # no fonts needed
SIGNAL_BASE=<SignalMonoNL-Regular.ttf> SIGNAL_JB=<JetBrainsMono-Regular.ttf> .venv/bin/python -m unittest discover -s tests -p 'test_transplant.py' -v
```


`tests/test_build.py` covers style names, font names and style bits, which fonts go into each zip, the donor mapping, the cask text (sha256 of the zip, font list) and instancing a donor at 450. It needs no built fonts; the instancing test skips unless `SIGNAL_JB_VARIABLE` points to JetBrains Mono's `JetBrainsMono[wght].ttf`. The GitHub workflow runs it before building.

`tests/test_transplant.py` checks the shaped output (blank cells then the wide glyph, every cell 600 wide, longest match wins), sequences added from a config, a sequence without a ligature being skipped with a warning, the names and style bits, the condensed scale, and that Chrome's font sanitizer (`ots`) accepts the file. Skipped when `SIGNAL_BASE` and `SIGNAL_JB` are unset; `SIGNAL_BASE_BOLD` adds a per-weight naming check.

## Release

1. Bump `VERSION`, tag `vX.Y.Z`. `.github/workflows/build.yml` runs the build tests, builds all weights in both widths and attaches the three zips and the two casks (`*.rb`).
2. Fonts install through casks in a tap repo, `dyriavin/homebrew-tap`: copy the generated `font-signal-mono.rb` and `font-signal-mono-term.rb` from the release into its `Casks/` folder. Version, sha256 and the font list are already filled in.
3. `brew install --cask dyriavin/tap/font-signal-mono`.

A submission to Homebrew's core cask repo needs a notable public project; not attempted.

## README screenshots

`artwork/readme.html` renders six views (`code`, `compare`, `glyphs`, `weights`, `widths`, `terminal`) from `.build/signal/SignalMonoTerm-*.ttf`; a missing font file falls back to monospace. `node artwork/capture.mjs [view ...]` writes `assets/readme/<View>.png` and `<View>-Light.png`. Run it after a full build, since `weights` and `widths` need every style. The terminal view is an HTML rendering, not a capture of a real terminal.

## Verified

A full build (all eight weights, both widths, both plans; Docker, Node 20, Debian bookworm, `--jobs 4`, about 17 minutes) ran end to end: compile, transplant, package. It produced 64 transplanted fonts, three zips of 32 fonts each, and both casks. All 64 fonts pass the browser font sanitizer (`ots`), every ligature cell is 600 wide (540 in SemiCondensed), and the README screenshots were rendered from them.

Not yet run: the GitHub workflow, the tap, and a real install in Ghostty or VS Code.

## Known limits

- SemiCondensed ligatures are JetBrains Mono's Normal ones squeezed horizontally to 540; JetBrains Mono has no semi-condensed donor.
- Only the sequences in `ligatures.toml` get JetBrains' shapes, and only if JetBrains Mono ligates them.
- Italic uses JetBrains' italic outlines on Iosevka's italic angle (11.8° against 9°).
