# Build and release

`tools/build.py` is the whole pipeline (`tools/check_fonts.py` checks its output). It runs Iosevka's own build, then adds JetBrains Mono's glyphs (as listed in `ligatures.toml`), then zips and writes the Homebrew casks.
Exact tool versions live in `tools/toolchain.lock.json`: Iosevka tag and commit, JetBrains Mono release and sha256, Node 20.20.0, ttfautohint 1.8.4, and the Nerd Fonts patcher image (`nerdfonts/patcher`, patcher 3.5.1) pinned by digest.

## Prerequisites

Node 20 with npm, ttfautohint, Git, Python 3.11 or newer. Docker for the `nerd` step (and so for `all`).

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
| `compile` | clones Iosevka at the locked tag, checks the commit, copies `private-build-plans.toml`, runs `npm install` and `npm run build -- ttf::LimenMonoNL ttf::LimenMonoTermNL`; each plan builds both widths (Normal 600, SemiCondensed 540), so eight weights give 32 fonts per plan |
| `transplant` | for each compiled font, `tools/transplant.py` takes the same-weight JetBrains Mono (downloaded once, sha256 checked) and writes the Limen Mono / Limen Mono Term font, using the glyphs and sequences in `--ligatures` (default `ligatures.toml`). A SemiCondensed font uses the same donor as its Normal twin; the donor glyphs are squeezed to the 540 cell. Regular is drawn at weight 450 (see the plan), so its donor is JetBrains Mono's variable font instanced at 450 with fontTools. Every final font, Limen Mono NL included, is named here (see [Font names](#font-names)) and written to `<work-dir>/fonts/<PostScript name>.ttf` |
| `nerd` | copies Limen Mono Term (both widths, 32 fonts) to `<work-dir>/nerd/in` and runs the pinned `nerdfonts/patcher` image over them with `--complete` (every icon set), `--jobs` fonts at a time. The patcher writes into its input (head flags), hence the copies. Each patched font gets `post.isFixedPitch` back (FontForge clears it; the advances are Limen Mono Term's), loses the WWS bit FontForge sets, is named "Limen Mono NF" by `transplant.set_names` and written to `<work-dir>/fonts` (`LimenMonoNF-Regular.ttf`, `LimenMonoNFCond-BoldItalic.ttf`). Default glyph width, not `--mono`: icons keep a one-cell advance and may overhang into the next cell, the variant Powerlevel10k's MesloLGS NF uses; `--mono` shrinks each icon into one cell |
| `package` | writes `LimenMono-<version>.zip`, `LimenMonoTerm-…`, `LimenMonoNL-…`, `LimenMonoNF-…` (or those named by `--zips`) into `<work-dir>/dist`, each with both widths of its family (32 fonts), `LICENSE` and `NOTICE` (for Limen Mono NF, `packaging/nerd-font/NOTICE`: the base notice plus every icon set, its licence, the MIT and Apache 2.0 texts), prints each sha256, and renders the casks `dist/font-limen-mono.rb`, `dist/font-limen-mono-term.rb` and `dist/font-limen-mono-nerd-font.rb` from `packaging/homebrew/cask.rb.in` (the zip's real sha256 and font list filled in) |

## Font names

Each width is its own family, so a terminal can name the family and need no style setting:

| Width (usWidthClass) | Families |
|---|---|
| Normal, 600 (5) | Limen Mono · Limen Mono Term · Limen Mono NL |
| SemiCondensed, 540 (4) | Limen Mono Cond · Limen Mono Term Cond · Limen Mono NL Cond |

Limen Mono NF and Limen Mono NF Cond follow the same rules (longest ID 1: `Limen Mono NF Cond ExtraLight`, 29). Their ID 0 adds the Nerd Fonts credit and ID 10 points to the icon licences in NOTICE.

The 540 cut is called "Cond" in names (short, so every legacy name ID 1 fits the 31 characters old Windows apps keep; the longest is `Limen Mono Term Cond ExtraLight`, 31) and keeps usWidthClass 4 (SemiCondensed), which is what it is (90% of Normal).
`transplant.style_names` sets the names from each font's own weight, slope and width:

- Regular, Italic, Bold, Bold Italic are one RIBBI family: name ID 1 is the family, ID 2 the style, no IDs 16/17.
- Other weights: ID 1 is `<family> <Weight>` with ID 2 `Regular` or `Italic`; IDs 16/17 hold the family and `<Weight> [Italic]`.
- ID 6 and the file name: `LimenMonoTermCond-BoldItalic`, `LimenMono-Regular`, `LimenMonoNL-LightItalic`.
- fsSelection REGULAR when ID 2 is `Regular`, BOLD and macStyle bold only for Bold, ITALIC and macStyle italic for italics. usWeightClass is 100-800; Regular is 400 though drawn at 450.
- ID 0, 5, 8-11 carry the Limen Mono copyright line, `Version <VERSION>`, and credits; ID 13/14 keep the OFL text and URL.

`tools/check_fonts.py <work-dir>/fonts [<work-dir>/dist/*.zip]` checks all of this, fails any ID 1 over 31 characters, and runs `ots` on every font. For Limen Mono NF it also checks `isFixedPitch`, that every advance is 0, one cell or two cells (as in Limen Mono Term), that `->` still shapes as one ligature over two cells, and that the Powerline and a few Nerd Fonts icons are present at one cell.

## What the transplant does

JetBrains Mono draws a ligature as blank cells plus one wide glyph in the last cell. `transplant.py` copies those glyphs (and the single characters in `glyphs`), scales them vertically to Iosevka's cap height (690/730) and horizontally to the cell (1.0 for 600, 0.9 for 540), and adds one chained `calt` rule per sequence, longest first. Iosevka's own ligatures are switched off in the plans, so nothing competes.

## ligatures.toml

```toml
glyphs = "!$+;`{}~"
sequences = [
  # arrows
  "->", "=>", "==>", "-->", "<-", "<--", "<==", "<=>", ...   # 75 in all, grouped by kind
]
```

- `glyphs`: a string of single characters whose Iosevka drawing is replaced by JetBrains Mono's.
- `sequences`: text sequences that become JetBrains Mono ligatures. `transplant.py` shapes each one with JetBrains Mono (uharfbuzz) and takes whatever it produces, so any sequence JetBrains Mono ligates works. A sequence it does not ligate gets no rule and a warning (JetBrains Mono 2.304 has none for `** += -= *= ~= =~ !~`).
- Rules run longest first, so `>>=` beats `>=` and `<=>` beats `<=`. Each sequence also gets two rules that match and change nothing (a feature file's `ignore sub`): the sequence right after its own first character, and the sequence right before its own last one. So nothing joins inside a longer run (`====`, `!!!`, `////`, `|---|`), close to what JetBrains Mono does. Where JetBrains Mono has a longer ligature that is not in the list (`;;;`, `???`, `####`), Limen Mono leaves the text plain.

To add `<$>` and `<*>`, append them to `sequences` and rebuild:

```sh
.venv/bin/python tools/build.py all --work-dir .build --ligatures ligatures.toml
```

`transplant.py` alone: `transplant.py BASE JB OUT --family "Limen Mono" [--config ligatures.toml]`.

## Tests

```sh
.venv/bin/pip install -r tests/requirements.txt
.venv/bin/python -m unittest discover -s tests -p 'test_build.py' -v      # no fonts needed
LIMEN_BASE=<LimenMonoNL-Regular.ttf> LIMEN_JB=<JetBrainsMono-Regular.ttf> .venv/bin/python -m unittest discover -s tests -p 'test_transplant.py' -v
```


`tests/test_build.py` covers style names, font names and style bits, which fonts go into each zip, the donor mapping, the cask text (sha256 of the zip, font list) and instancing a donor at 450. It needs no built fonts; the instancing test skips unless `LIMEN_JB_VARIABLE` points to JetBrains Mono's `JetBrainsMono[wght].ttf`. The GitHub workflow runs it before building.

`tests/test_transplant.py` checks the shaped output (blank cells then the wide glyph, every listed sequence joins, every cell 600 wide, longest match wins for overlapping sequences such as `>=`/`>>=` and `<=`/`<=>`, nothing joins inside `====` or `////`), sequences added from a config, a sequence without a ligature being skipped with a warning, the names and style bits, the condensed scale, and that Chrome's font sanitizer (`ots`) accepts the file. Skipped when `LIMEN_BASE` and `LIMEN_JB` are unset; `LIMEN_BASE_BOLD` adds a per-weight naming check.

## Release

Releases are automatic and tag-only. `.github/workflows/build.yml` runs on every push to `main` (the default branch) and on manual dispatch:

1. **plan** (contents: read): runs `test_build.py`, `test_release.py` and `test_tap.py`, then `scripts/release.py` reads the Conventional Commits since the highest `v*` tag. `feat` bumps minor; `fix`, `perf`, `refactor` bump patch; `type!:` or a `BREAKING CHANGE:` footer bumps major, or minor while the version is 0.x. `docs`, `chore`, `ci`, `test`, `style`, `build` and non-conventional subjects release nothing. With no tag yet, the first releasable push ships `VERSION` (0.1.0) unchanged. When a release is due it also runs `scripts/tap.sh check` (a dry-run push with `TAP_TOKEN`) and fails before the build if the token cannot push.
2. **build** (only when a release is due, or on a dry run): writes the computed version to `VERSION`, builds the 96 fonts (`compile`, `transplant`, `package --zips LimenMono,LimenMonoTerm,LimenMonoNL`), checks them with `tools/check_fonts.py` (ots) and uploads the three zips and two casks as artifact `limen-mono`.
   **nerd-font** (after build, 60-minute timeout): takes the 32 Limen Mono Term fonts from that artifact's `LimenMonoTerm` zip, runs `build.py nerd` (Docker) and `package --zips LimenMonoNF`, checks the fonts and uploads `LimenMonoNF-<version>.zip` and `font-limen-mono-nerd-font.rb` as artifact `limen-mono-nerd-font`. It is its own job so the build job's 120 minutes are not shared with the patcher. The Iosevka clone with its `node_modules` and the JetBrains Mono download are cached, keyed on `tools/toolchain.lock.json` and `private-build-plans.toml`.
3. **release** (only on `main`, not a dry run; the only job with contents: write): downloads both artifacts into `dist/` (four zips, three casks), commits `VERSION` and the new `CHANGELOG.md` section on a detached commit, pushes only its tag `vX.Y.Z`, and runs `gh release create` with the zips and casks. `main` is never pushed, so no branch-protection bypass is needed and nothing re-triggers the workflow (pushes made with `GITHUB_TOKEN` start no workflows). The released `CHANGELOG.md` lives in each tag and in the release notes; the copy on `main` stays the seed.
4. **tap**: with the `TAP_TOKEN` secret set, `scripts/tap.sh update` copies the casks to `Casks/` in `dyriavin/homebrew-tap` and commits to its default branch; without it the step is skipped with a notice.

Tap repair or token test, without a release: `gh workflow run tap.yml -f tag=vX.Y.Z` pushes that release's casks (no commit if unchanged, but the push permission is still checked). Use the latest tag; an older one rolls the casks back.

Dry run: `gh workflow run build.yml --ref <branch> -f dry_run=true` computes the version and builds, without tag, release or tap. A concurrency group keeps releases from overlapping; dry runs run on their own.

Local preview: `python3 scripts/release.py` prints `release=`, `version=`, `tag=`; `--notes FILE` writes the section.

Owner setup:
- Create `dyriavin/homebrew-tap` (with a default branch, e.g. an initial README).
- Fine-grained PAT, resource owner `dyriavin`, repository access only `dyriavin/homebrew-tap`, permission Contents: Read and write (Metadata: read is implied). Save it in this repo as secret `TAP_TOKEN` (`gh secret set TAP_TOKEN -R dyriavin/limen-mono`).
- Actions settings can stay at the default read-only token; the release job asks for contents: write itself.
- If `main` gets branch protection or a ruleset later, nothing changes: only tags are pushed. A tag ruleset on `v*` would need `github-actions` as a bypass actor.

Install: `brew install --cask dyriavin/tap/font-limen-mono`. A submission to Homebrew's core cask repo needs a notable public project; not attempted.

## README screenshots

The README images are blocks of the site in `site/`. `python site/subset.py .build/fonts` writes the woff2 subsets, `site/fonts.css` and `site/facts.json` from the built fonts and stops if any ligature in `ligatures.toml` shapes differently in a subset. `node artwork/capture.mjs [view ...]` serves `site/` locally and writes `assets/readme/<View>.png` and `<View>-Light.png` (views: `hero`, `editor`, `terminal`, `diff`, `logs`, `ligatures`, `ambiguous`, `weights`, `widths`); it fails if any font face does not load. The scenes are HTML renderings, not captures of real apps.

## Verified

A full build (all eight weights, both widths, both plans; Docker `node:20-bookworm` on aarch64, `--jobs 6`: compile about 11 minutes, transplant and package under 2) ran end to end. It produced 96 fonts (64 transplanted, 32 NL renamed), three zips of 32 fonts each with `LICENSE` and `NOTICE`, and both casks. `tools/check_fonts.py` passes on all 96: names and style bits, every ID 1 within 31 characters, and the browser font sanitizer (`ots`). Every ligature cell is 600 wide (540 in Cond), and the README screenshots were rendered from these fonts.

Limen Mono NF: `build.py nerd --jobs 10` then `package` on that build's 96 fonts (Docker on an arm64 Mac, image pinned in the lock) took 191 s for the 32 patched fonts; an earlier run of the same patch took 598 s while the machine was busy. `check_fonts.py` passes on all 128 fonts and the four zips. Advances, `->`/`===`/`!=` shaping and the hinting tables (`fpgm`, `prep`, `cvt`, `gasp`) match Limen Mono Term; FontForge moves some maths italic points by 1 unit, and the patcher replaces the Braille block and the Powerline glyphs with its own (box drawing stays Iosevka's).

Not yet run: the GitHub workflow (the nerd-font job included), the tap, and a real install in Ghostty or VS Code.

## Known limits

- SemiCondensed ligatures are JetBrains Mono's Normal ones squeezed horizontally to 540; JetBrains Mono has no semi-condensed donor.
- Only the sequences in `ligatures.toml` get JetBrains' shapes, and only if JetBrains Mono ligates them.
- Italic uses JetBrains' italic outlines on Iosevka's italic angle (11.8° against 9°).
