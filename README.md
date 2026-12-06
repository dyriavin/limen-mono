<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/Compare.png">
    <img src="assets/readme/Compare-Light.png" alt="Iosevka letters with JetBrains Mono symbols: the same arrows and comparisons in JetBrains Mono, Signal Mono and Signal Mono NL" width="100%">
  </picture>
</p>

<h1 align="center">Signal Mono</h1>

<p align="center">
  Iosevka's compact letters, JetBrains Mono's symbols.<br>
  A programming typeface for editors and terminals.
</p>

<p align="center">
  <a href="./LICENSE"><img src="https://img.shields.io/badge/license-OFL%201.1-343330?style=flat-square&labelColor=101010" alt="License: SIL Open Font License 1.1"></a>
</p>

<p align="center">
  <a href="#what-it-looks-like"><strong>Look</strong></a>
  &nbsp;·&nbsp;
  <a href="#choose-your-signal"><strong>Families</strong></a>
  &nbsp;·&nbsp;
  <a href="#installation"><strong>Install</strong></a>
  &nbsp;·&nbsp;
  <a href="#condensed">Condensed</a>
  &nbsp;·&nbsp;
  <a href="#configure-the-ligatures">Ligatures</a>
  &nbsp;·&nbsp;
  <a href="#why-signal-mono">Why</a>
</p>

<br>

Signal Mono is a free, open-source programming typeface: eight weights, upright and italic, in two
widths (Normal and SemiCondensed), in three families for editors, terminals, and apps that cannot turn
ligatures off. The letters come from
[Iosevka](https://github.com/be5invis/Iosevka), tuned with the design settings of
[Ioskeley Mono](https://github.com/ahatem/IoskeleyMono). The arrows, comparisons and punctuation
(`=> -> ==> ---> != !== !! == ===` and `! $ + ; \` { }`) are drawn as in
[JetBrains Mono](https://github.com/JetBrains/JetBrainsMono), and the list is [configurable](#configure-the-ligatures).

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/Code.png">
    <img src="assets/readme/Code-Light.png" alt="Signal Mono Term showing a code sample with arrow and comparison ligatures" width="100%">
  </picture>
</p>

## What it looks like

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/Glyphs.png">
    <img src="assets/readme/Glyphs-Light.png" alt="The Signal Mono Term character set: capitals, lowercase, digits and punctuation, beside large single-storey g, dotted zero, open 6 and 9 and the flat hooks of f and t" width="100%">
  </picture>
</p>

Compact, upright letters with a few deliberate forms: a single-storey `g`, a dotted zero, an open `6` and `9`,
and flat hooks on `f`, `j` and `t`. `i`, `l` and capital `I` keep serifs so they stay apart; dots are square.
Cap height is 690 units, x-height 520, ascender 740 (units per em 1000).

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/Weights.png">
    <img src="assets/readme/Weights-Light.png" alt="Signal Mono Term in eight weights from Thin to ExtraBold, upright and italic" width="100%">
  </picture>
</p>

Eight weights, Thin to ExtraBold, each with an italic. They are the weights JetBrains Mono also has, so every
ligature has a donor of the same weight. Italics lean at 11.8°.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/Terminal.png">
    <img src="assets/readme/Terminal-Light.png" alt="A terminal window set in Signal Mono Term with ANSI colours: a git diff, a directory listing and git status, with the not-equal ligature in the diff" width="100%">
  </picture>
</p>

<sub>An HTML rendering of Signal Mono Term with ANSI colours, not a capture of a real terminal.</sub>

Term spacing keeps arrows and box drawing inside the cell, and Term is the family for terminals (Ghostty, kitty,
iTerm2). Diffs, paths and prompts stay on a strict grid; `!=` above is one ligature across two cells.

## Why Signal Mono

I like Iosevka's proportions and Berkeley Mono's feel, and I find JetBrains Mono's symbols the clearest.
No font had all three, so Signal Mono is built: Iosevka's own build, then a small script
([tools/transplant.py](./tools/transplant.py)) that copies JetBrains Mono's ligature and punctuation
glyphs in, rescaled to Iosevka's cap height. Nothing is redrawn by hand.

## Choose Your Signal

| Family | Use it for |
|---|---|
| **Signal Mono** | Editors and apps. Normal spacing, JetBrains-style ligatures. |
| **Signal Mono Term** | Terminals (Ghostty, kitty, iTerm2). Term spacing keeps arrows and box drawing inside the cell. |
| **Signal Mono NL** | Apps that cannot turn ligatures off (Xcode). Same letters, no ligatures. |

Every family comes in eight weights, upright and italic, and two widths: **Normal** (600 units) and
**SemiCondensed** (540 units). NL has no ligatures; the other two draw the ones listed in `ligatures.toml`.

## Condensed

Condensed means narrower letters, so more columns fit in the same window. Signal Mono ships **SemiCondensed**:
every character is 540 units wide instead of 600 (90%), about 11% more columns on a line. It is a full set in
all three families, eight weights, upright and italic. The ligatures are squeezed to the narrower cell with
the letters.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/Widths.png">
    <img src="assets/readme/Widths-Light.png" alt="The same three lines of code in the same window width: Normal fits 76 columns, SemiCondensed fits 85" width="100%">
  </picture>
</p>

<sub>Same code, same 24px size, same window; the column counts are the window width divided by the cell.</sub>

The SemiCondensed fonts install next to the Normal ones. Look for "SemiCondensed" in your font picker; depending
on the app it appears as a style of the family or as its own family, so check the exact installed name before
you put it in a config file.

## Configure the ligatures

Which glyphs and sequences come from JetBrains Mono is a file, [`ligatures.toml`](./ligatures.toml):

```toml
glyphs = "!$+;`{}"
sequences = ["->", "=>", "==>", "-->", "--->", "!=", "!==", "!!", "==", "==="]
```

- `glyphs`: single characters redrawn from JetBrains Mono.
- `sequences`: text that becomes a JetBrains Mono ligature. Each one is shaped with JetBrains Mono itself, so any
  sequence JetBrains Mono ligates can be added. One it does not ligate is skipped with a warning.

To add `<=` and `|>`, append them and rebuild:

```toml
sequences = ["->", "=>", "==>", "-->", "--->", "!=", "!==", "!!", "==", "===", "<=", "|>"]
```

```sh
python tools/build.py all --work-dir .build --ligatures ligatures.toml
```

Longer sequences win over shorter ones. Details: [docs/BUILD_AND_RELEASE.md](docs/BUILD_AND_RELEASE.md#ligaturestoml).

## Downloads

Not released yet. Build it from source (below); the first release will attach `SignalMono-<version>.zip`,
`SignalMonoTerm-<version>.zip` and `SignalMonoNL-<version>.zip`, each with the licence and every weight, upright and italic, in both widths.

## Installation

### Package managers

Planned, once a release exists (see [docs/BUILD_AND_RELEASE.md](docs/BUILD_AND_RELEASE.md)):

```sh
brew install --cask dyriavin/tap/font-signal-mono
brew install --cask dyriavin/tap/font-signal-mono-term
```

### Manual installation

Unzip a release and copy the `.ttf` files into `~/Library/Fonts` (macOS), `~/.local/share/fonts`
(Linux; then `fc-cache -f`), or right-click and install (Windows).

### Editors and terminals

Use the name of the family you installed: `Signal Mono`, `Signal Mono Term`, or `Signal Mono NL`. For SemiCondensed, check the exact installed name in your font picker (see [Condensed](#condensed)).

**VS Code / Cursor**

```json
{
  "editor.fontFamily": "'Signal Mono', monospace",
  "editor.fontLigatures": true,
  "editor.fontWeight": "400",
  "editor.fontSize": 14.5,
  "editor.lineHeight": 1.55
}
```

In VS Code's integrated terminal use `"terminal.integrated.fontFamily": "'Signal Mono Term'"`.
For an app that cannot disable ligatures, install NL and use `Signal Mono NL`.

**Ghostty**

```ini
font-family = Signal Mono Term
font-size = 14
```

**Kitty**

```conf
font_family      Signal Mono Term
bold_font        auto
italic_font      auto
bold_italic_font auto
font_size        14.0
```

## Type Details

| Metric | Value |
|---|---|
| Units per em | 1000 |
| Cap height | 690 |
| x-height | 520 |
| Advance | 600 Normal · 540 SemiCondensed |
| Italic angle | 11.8° |
| Widths | Normal · SemiCondensed (90% of Normal) |
| Weights | Thin 100 · ExtraLight 200 · Light 300 · Regular 400 · Medium 500 · SemiBold 600 · Bold 700 · ExtraBold 800 |

The weights are the ones JetBrains Mono also has, so every ligature has a donor in the same weight.
Where an application exposes OpenType features:

| Feature | Effect |
|---|---|
| `calt` | The JetBrains-style ligatures in Signal Mono and Signal Mono Term; NL has none. |
| `zero` | Optional slashed zero; the default is dotted. |

The build plan ([private-build-plans.toml](./private-build-plans.toml)) defines the forms, widths, slopes and
metrics above. The sequences and glyphs taken from JetBrains Mono are listed in `ligatures.toml`; the defaults are
`-> => ==> --> ---> != !== !! == ===` and `! $ + ; \` { }`. Other sequences (`<=`, `>=`, `<-`, `|>`) stay plain until you
add them ([configure the ligatures](#configure-the-ligatures)). Italics use JetBrains Mono's italic ligature
outlines on Iosevka's italic angle.

## Build from Source

Needs Node 20, ttfautohint and Python 3.11+. Full steps, the release flow and what is verified:
[docs/BUILD_AND_RELEASE.md](docs/BUILD_AND_RELEASE.md).

```sh
python -m venv .venv && .venv/bin/pip install -r tools/requirements.txt
.venv/bin/python tools/build.py all --work-dir .build
node artwork/capture.mjs        # regenerates the README screenshots
```

## Contributing

Issues and pull requests are welcome. Run the tests first
([docs/BUILD_AND_RELEASE.md](docs/BUILD_AND_RELEASE.md#tests)); a change to a glyph or a ligature needs a
new screenshot in `assets/readme/`.

## License and Acknowledgments

Signal Mono is licensed under the SIL Open Font License 1.1 ([LICENSE](./LICENSE)). It is built on
Iosevka by Renzhi Li, Ioskeley Mono by Ahmed Hatem, and JetBrains Mono by The JetBrains Mono Project
Authors. All three are OFL 1.1 and none reserves a font name.
