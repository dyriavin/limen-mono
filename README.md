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
  <a href="#choose-your-signal"><strong>Families</strong></a>
  &nbsp;·&nbsp;
  <a href="#installation"><strong>Install</strong></a>
  &nbsp;·&nbsp;
  <a href="#editors-and-terminals">Editors and terminals</a>
  &nbsp;·&nbsp;
  <a href="#why-signal-mono">Why</a>
</p>

<br>

Signal Mono is a free, open-source programming typeface: eight weights, upright and italic, in three
families for editors, terminals, and apps that cannot turn ligatures off. The letters come from
[Iosevka](https://github.com/be5invis/Iosevka), tuned with the design settings of
[Ioskeley Mono](https://github.com/ahatem/IoskeleyMono). The arrows, comparisons and punctuation
(`=> -> ==> ---> != !== !! == ===` and `! $ + ; \` { }`) are drawn as in
[JetBrains Mono](https://github.com/JetBrains/JetBrainsMono).

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/Code.png">
    <img src="assets/readme/Code-Light.png" alt="Signal Mono Term showing a code sample with arrow and comparison ligatures" width="100%">
  </picture>
</p>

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

## Downloads

Not released yet. Build it from source (below); the first release will attach `SignalMono-<version>.zip`,
`SignalMonoTerm-<version>.zip` and `SignalMonoNL-<version>.zip`, each with the licence.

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

Use the name of the family you installed: `Signal Mono`, `Signal Mono Term`, or `Signal Mono NL`.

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
| Advance | 600 |
| Italic angle | 11.8° |
| Weights | Thin 100 · ExtraLight 200 · Light 300 · Regular 400 · Medium 500 · SemiBold 600 · Bold 700 · ExtraBold 800 |

The weights are the ones JetBrains Mono also has, so every ligature has a donor in the same weight.
Where an application exposes OpenType features:

| Feature | Effect |
|---|---|
| `calt` | The JetBrains-style ligatures in Signal Mono and Signal Mono Term; NL has none. |
| `zero` | Optional slashed zero; the default is dotted. |

JetBrains shapes today: `-> => ==> --> ---> != !== !! == ===`, and the glyphs `! $ + ; \` { }`.
Other sequences (`<=`, `>=`, `<-`, `|>`) are plain until added to `SEQUENCES` in
[tools/transplant.py](./tools/transplant.py). One width only: JetBrains Mono has no semi-condensed donor.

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
