<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/Hero.png">
    <img src="assets/readme/Hero-Light.png" alt="Limen Mono specimen: the name in large type, the tagline, and a TypeScript snippet whose arrows and comparisons render as JetBrains Mono ligatures" width="100%">
  </picture>
</p>

<h1 align="center">Limen Mono</h1>

<p align="center">
  A typeface between structure and expression.<br>
  Iosevka's compact letters with JetBrains Mono's arrows and punctuation, for editors and terminals.
</p>

<p align="center">
  <a href="https://github.com/dyriavin/limen-mono/releases/latest"><img src="https://img.shields.io/github/v/release/dyriavin/limen-mono?style=flat-square&label=release&labelColor=101010&color=343330" alt="Latest release"></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/license-OFL%201.1-343330?style=flat-square&labelColor=101010" alt="License: SIL Open Font License 1.1"></a>
  <a href="https://github.com/dyriavin/limen-mono/actions/workflows/build.yml"><img src="https://img.shields.io/github/actions/workflow/status/dyriavin/limen-mono/build.yml?style=flat-square&label=build&labelColor=101010&color=343330" alt="Build status"></a>
</p>

<p align="center">
  <a href="#gallery"><strong>Gallery</strong></a>
  &nbsp;·&nbsp;
  <a href="#install"><strong>Install</strong></a>
  &nbsp;·&nbsp;
  <a href="#configure-the-ligatures">Ligatures</a>
  &nbsp;·&nbsp;
  <a href="#how-it-is-built">How it is built</a>
  &nbsp;·&nbsp;
  <a href="#faq">FAQ</a>
</p>

<br>

Limen Mono is a free, open-source programming typeface. The letters are
[Iosevka](https://github.com/be5invis/Iosevka), built with the design settings of
[Ioskeley Mono](https://github.com/ahatem/IoskeleyMono). The arrows, comparisons and a few punctuation marks are
[JetBrains Mono](https://github.com/JetBrains/JetBrainsMono)'s, copied in by a script. Which ones is a
[list you can edit](#configure-the-ligatures).

## Features

- **Three families:** Limen Mono for editors, Limen Mono Term for terminals, and Limen Mono NL for apps that cannot turn ligatures off.
- **Two widths:** Normal (600 units) and Condensed (540 units, 90%), which fits about 11% more columns in the same window. Condensed installs as its own family, such as `Limen Mono Condensed`.
- **Eight weights,** Thin to ExtraBold, each with an italic: 32 styles per family and 96 font files in all.
- **JetBrains Mono ligatures:** `-> => ==> --> ---> != !== !! == ===`, plus JetBrains' drawings of `! $ + ; ` { }`. Other sequences stay plain until you add them.
- **Easy to tell apart:** dotted zero, serifed `i`, `l` and `I`, open `6` and `9`, single-storey `g`.
- **Latin and Cyrillic** in every style.
- **SIL Open Font License 1.1.** Free to use, embed, modify and redistribute.

## Gallery

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/Specimen.png">
    <img src="assets/readme/Specimen-Light.png" alt="Limen Mono Regular character set: upper and lower case ASCII, accented Latin, Cyrillic upper and lower case, numerals with fractions and currency, ASCII punctuation, quotes, dashes and arrows" width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/Ambiguous.png">
    <img src="assets/readme/Ambiguous-Light.png" alt="Easily confused characters side by side in Limen Mono: 0 O o, 1 l I and bar, 5 S, B 8, and rn beside m" width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/Ligatures.png">
    <img src="assets/readme/Ligatures-Light.png" alt="Every sequence in ligatures.toml, plain in Limen Mono NL on the left and as a JetBrains Mono ligature in Limen Mono on the right, plus the seven single glyphs taken from JetBrains Mono" width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/Code.png">
    <img src="assets/readme/Code-Light.png" alt="Four code panels in Limen Mono Regular: Go, TypeScript, Python and Rust with syntax colours and arrow and comparison ligatures" width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/Weights.png">
    <img src="assets/readme/Weights-Light.png" alt="Limen Mono in eight weights from Thin 100 to ExtraBold 800, upright and italic, each line showing arrows, a dotted zero, g, not-equal and 69" width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/Italic.png">
    <img src="assets/readme/Italic-Light.png" alt="The same Rust snippet, English pangram and Russian pangram in Limen Mono Regular and Italic side by side" width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/Widths.png">
    <img src="assets/readme/Widths-Light.png" alt="The same three lines of TypeScript at 24px in the same window: Limen Mono fits fewer columns than Limen Mono Condensed" width="100%">
  </picture>
</p>

<sub>Same code, size and window. Each column count is the window width divided by the cell width measured from the font file.</sub>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/Terminal.png">
    <img src="assets/readme/Terminal-Light.png" alt="A terminal session in Limen Mono Term with ANSI colours: jq printing JSON, a git diff of ligatures.toml, a listing of the release zips and a shell test" width="100%">
  </picture>
</p>

<sub>An HTML rendering of the real Limen Mono Term font with ANSI colours, not a screenshot of a terminal.
Every image here is rendered from the built font files by [`artwork/capture.mjs`](./artwork/capture.mjs).</sub>

## Install

### Homebrew (macOS)

Planned for the first release. The tap `dyriavin/homebrew-tap` does not exist yet, so these commands will not work until then:

```sh
brew install --cask dyriavin/tap/font-limen-mono        # Limen Mono and Limen Mono Condensed
brew install --cask dyriavin/tap/font-limen-mono-term   # Limen Mono Term and Limen Mono Term Condensed
```

### Manual

Each release has three zips: `LimenMono-<version>.zip`, `LimenMonoTerm-<version>.zip` and `LimenMonoNL-<version>.zip`.
Each holds 32 `.ttf` files (both widths, eight weights, upright and italic), the licence and a notice.
No release is published yet; until the first one, [build from source](#build-from-source).

- **macOS:** open the `.ttf` files in Font Book and choose Install, or copy them to `~/Library/Fonts`.
- **Linux:** copy them to `~/.local/share/fonts`, then run `fc-cache -f`.
- **Windows:** select the files, right-click and choose Install.

Restart open apps so they see the new fonts.

### Editors and terminals

Use the family name: `Limen Mono`, `Limen Mono Term` or `Limen Mono NL`. Add ` Condensed` for the narrow width, for example `Limen Mono Term Condensed`.

**VS Code / Cursor** (`settings.json`)

```json
{
  "editor.fontFamily": "'Limen Mono', monospace",
  "editor.fontLigatures": true,
  "editor.fontSize": 14,
  "terminal.integrated.fontFamily": "'Limen Mono Term'"
}
```

**Ghostty** (`~/.config/ghostty/config`)

```ini
font-family = "Limen Mono Term"
font-size = 14
# narrower: font-family = "Limen Mono Term Condensed"
# no ligatures: font-feature = -calt
```

**Kitty** (`kitty.conf`)

```conf
font_family      Limen Mono Term
bold_font        auto
italic_font      auto
bold_italic_font auto
font_size        14.0
```

**iTerm2:** Settings → Profiles → Text → Font, pick Limen Mono Term. Tick "Use ligatures" to see them.

**Zed** (`settings.json`)

```json
{
  "buffer_font_family": "Limen Mono",
  "buffer_font_size": 14,
  "terminal": { "font_family": "Limen Mono Term" }
}
```

Zed shows ligatures by default; `"buffer_font_features": { "calt": false }` turns them off.

**JetBrains IDEs:** Settings → Editor → Font, pick Limen Mono and tick "Enable ligatures". For the terminal,
use Settings → Editor → Color Scheme → Console Font.

## Configure the ligatures

**Turn them off** in your app (`editor.fontLigatures: false`, `font-feature = -calt`, `"calt": false`), or install Limen Mono NL, which has none.

**Change the list.** Which glyphs and sequences come from JetBrains Mono is set in one file, [`ligatures.toml`](./ligatures.toml):

```toml
glyphs = "!$+;`{}"
sequences = ["->", "=>", "==>", "-->", "--->", "!=", "!==", "!!", "==", "==="]
```

- `glyphs`: single characters redrawn as JetBrains Mono draws them.
- `sequences`: text that becomes a JetBrains Mono ligature. Any sequence JetBrains Mono ligates can be added; one it does not ligate is skipped with a warning. Longer sequences win over shorter ones.

To add `<=` and `|>`, append them and rebuild ([build from source](#build-from-source)):

```toml
sequences = ["->", "=>", "==>", "-->", "--->", "!=", "!==", "!!", "==", "===", "<=", "|>"]
```

## Character set

| | |
|---|---|
| Scripts | Basic Latin, Latin-1, Latin Extended-A and -B, Greek, the full Cyrillic block |
| Figures | Dotted zero by default, slashed zero through the `zero` feature |
| Symbols | Arrows, maths operators, box drawing, block elements, Braille and the Powerline separators, all from Iosevka. About 11,000 glyphs per font |
| Metrics | 1000 units per em; cap height 690, x-height 520; cell 600 (Normal) or 540 (Condensed); italic angle 12° |
| Weights | Thin 100, ExtraLight 200, Light 300, Regular 400 (drawn at 450), Medium 500, SemiBold 600, Bold 700, ExtraBold 800 |

## How it is built

1. **Compile.** [`tools/build.py`](./tools/build.py) runs Iosevka's own build at a pinned tag with [`private-build-plans.toml`](./private-build-plans.toml). That file holds the Ioskeley-derived letter forms, both widths and every weight, with Iosevka's ligatures switched off.
2. **Transplant.** [`tools/transplant.py`](./tools/transplant.py) shapes each sequence in `ligatures.toml` with the matching weight of JetBrains Mono. It copies the resulting glyphs, scales them to Iosevka's cap height and cell width, and adds one `calt` rule per sequence. No glyph is drawn by hand.
3. **Package.** The zips and Homebrew casks are written with the real sha256 of each zip.

Exact tool versions are in [`tools/toolchain.lock.json`](./tools/toolchain.lock.json); the full steps and the release flow are in
[docs/BUILD_AND_RELEASE.md](./docs/BUILD_AND_RELEASE.md).

### Build from source

Needs Node 20, ttfautohint, Git and Python 3.11+. A full build takes about 17 minutes in a Linux container.

```sh
python -m venv .venv && .venv/bin/pip install -r tools/requirements.txt
.venv/bin/python tools/build.py all --work-dir .build
node artwork/capture.mjs        # re-renders the README images from .build/fonts
```

## FAQ

**Why not just use JetBrains Mono or Iosevka?**
JetBrains Mono's symbols are very clear, but its letters are wide. Iosevka's letters are compact and configurable, but its
arrows and comparisons look different from JetBrains Mono's. Limen Mono is for people who want Iosevka's letters with
JetBrains Mono's symbols. If either font already suits you, keep it.

**Why is Regular drawn at 450?**
Regular is drawn at weight 450 and still named Regular (weight class 400), so body text sits a little heavier than
Iosevka's default Regular. JetBrains Mono is instanced at the same 450, so the transplanted ligatures match the letters.

**What do Term and NL mean?**
*Term* uses Iosevka's terminal spacing, which keeps arrows and box drawing inside the cell. Use it in terminals.
*NL* means "no ligatures": the same letters with no programming ligatures, for apps that cannot turn them off.

**Is Condensed a separate font?**
Yes. Each family also comes as a Condensed family (540-unit cell instead of 600): `Limen Mono Condensed`,
`Limen Mono Term Condensed` and `Limen Mono NL Condensed`. Its ligatures are JetBrains Mono's, squeezed to the narrower cell.

## Comparison

| | Limen Mono | JetBrains Mono | Iosevka | Berkeley Mono |
|---|---|---|---|---|
| Licence | SIL OFL 1.1 | SIL OFL 1.1 | SIL OFL 1.1 | Commercial (U.S. Graphics Company) |
| Letters | Iosevka, Ioskeley settings | Its own design | Its own design, configurable | Its own design |
| Programming ligatures | JetBrains Mono's, chosen list | Yes | Yes, its own set | See vendor |
| Ligature-free version | Limen Mono NL | JetBrains Mono NL | Yes (separate build) | See vendor |
| Widths | Normal, Condensed | One | Several (build options) | See vendor |
| Build your own | Yes (`ligatures.toml`, build plans) | Open sources, no build options | Yes, a full build system | See vendor |

Facts about other fonts are from their public pages; check them before you rely on them. Berkeley Mono is a paid,
closed font, so no files or design from it are used here.

## Credits and licence

Limen Mono is licensed under the SIL Open Font License 1.1 ([LICENSE](./LICENSE)). It is built on:

- [Iosevka](https://github.com/be5invis/Iosevka) by Renzhi Li (Belleve Invis), OFL 1.1
- [Ioskeley Mono](https://github.com/ahatem/IoskeleyMono) by Ahmed Hatem, whose design settings shape the letters, OFL 1.1
- [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) by The JetBrains Mono Project Authors, the source of the ligatures and punctuation, OFL 1.1

None of the three reserves a font name. Limen Mono is not affiliated with or endorsed by JetBrains, the Iosevka project or U.S. Graphics.
