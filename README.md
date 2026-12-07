<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/Hero.png">
    <img src="assets/readme/Hero-Light.png" alt="Limen Mono: the name in large type, the tagline, a specimen of letters and JetBrains Mono ligatures, and the family's numbers: 11,436 glyphs in Regular, 8 weights, 2 widths, 75 ligatures, 3 families, SIL OFL" width="100%">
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
  <a href="https://github.com/dyriavin/limen-mono/actions/workflows/build.yml"><img src="https://img.shields.io/github/actions/workflow/status/dyriavin/limen-mono/build.yml?branch=main&style=flat-square&label=build&labelColor=101010&color=343330" alt="Build status"></a>
</p>

<p align="center">
  <a href="https://dyriavin.github.io/limen-mono/"><strong>Website</strong></a>
  &nbsp;·&nbsp;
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
- **Limen Mono NF:** Limen Mono Term with every [Nerd Fonts](https://github.com/ryanoasis/nerd-fonts) icon (Powerline, Font Awesome, Material Design, Devicons, Octicons, Codicons and more), for Powerlevel10k, Starship and icon-aware `ls`. Same letters, ligatures and cell.
- **Two widths:** Normal (600 units) and Cond, a condensed cut (540 units, 90%) that fits about 11% more columns in the same window. Cond installs as its own family, such as `Limen Mono Cond`.
- **Eight weights,** Thin to ExtraBold, each with an italic: 32 styles per family and 96 font files in all.
- **JetBrains Mono ligatures,** 75 of them: arrows `-> => ==> --> <- <-- <== <=> <==> <-> ->> <<- =>> >- -< >>- -<< ~> <~ |> <| <|>`, comparisons `== === != !== =/= >= <= <>`, `&& || !! << >> <<< >>>`, assignments `:= ::= |= ||= /= ^= <<= >>=`, `:: ::: .. ... ..< ?. ?? ?:`, comments and markup `// /// /* /** */ <!-- </ /> </> ## ### ---`, and `++ -- ;; |- -| #{ #[ #( #? #_`. Plus JetBrains' drawings of `` ! $ + ; ` { } ~ ``. Nothing joins inside a longer run of one character (`====`, `////`), and other sequences stay plain until you add them.
- **Easy to tell apart:** dotted zero, serifed `i`, `l` and `I`, open `6` and `9`, single-storey `g`.
- **Latin and Cyrillic** in every style.
- **SIL Open Font License 1.1.** Free to use, embed, modify and redistribute.

## Gallery

More on the site: **[dyriavin.github.io/limen-mono](https://dyriavin.github.io/limen-mono/)**, with live scenes, a weight and width switcher and a tester.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/Editor.png">
    <img src="assets/readme/Editor-Light.png" alt="An editor window in Limen Mono at 14px: file tree, tabs, and a TypeScript file whose arrows and comparisons render as JetBrains Mono ligatures" width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/Terminal.png">
    <img src="assets/readme/Terminal-Light.png" alt="A terminal window in Limen Mono Term: git log with a branch graph, go test output with a failure, a tree listing in box drawing and bars in block elements" width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/Diff.png">
    <img src="assets/readme/Diff-Light.png" alt="A split diff review in Limen Mono at 13px: a Go function before and after, added and removed lines marked with plus and minus, and a review comment" width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/Logs.png">
    <img src="assets/readme/Logs-Light.png" alt="A log viewer in Limen Mono at 13px: timestamps, levels shown by glyph and word (info, ok, warn, error, debug), services and messages" width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/Ligatures.png">
    <img src="assets/readme/Ligatures-Light.png" alt="Every sequence in ligatures.toml, plain with ligatures off beside the JetBrains Mono ligature, plus the eight single glyphs taken from JetBrains Mono beside Iosevka's drawings" width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/Ambiguous.png">
    <img src="assets/readme/Ambiguous-Light.png" alt="Easily confused characters in Limen Mono: 0 O o, 1 l I and bar, i l and exclamation mark, 5 S $, B 8 &amp;, 6 9 g, rn beside m, braces and brackets, quotes and backtick, punctuation" width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/Weights.png">
    <img src="assets/readme/Weights-Light.png" alt="Limen Mono in eight weights from Thin 100 to ExtraBold 800, upright and italic, each line showing an arrow function with a not-equal ligature" width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/Widths.png">
    <img src="assets/readme/Widths-Light.png" alt="The same three lines of TypeScript at 18px in the same box: Limen Mono fits fewer columns than Limen Mono Cond" width="100%">
  </picture>
</p>

<sub>Column counts are measured from the loaded fonts. Every image here is a block of the site, set in subsets of the
built font files and rendered by [`artwork/capture.mjs`](./artwork/capture.mjs); none is a screenshot of a real app.</sub>

## Install

### Homebrew (macOS)

If Homebrew refuses to load from an untrusted tap, run `brew trust dyriavin/tap` first.

```sh
brew install --cask dyriavin/tap/font-limen-mono        # Limen Mono and Limen Mono Cond
brew install --cask dyriavin/tap/font-limen-mono-term   # Limen Mono Term and Limen Mono Term Cond
brew install --cask dyriavin/tap/font-limen-mono-nerd-font   # Limen Mono NF and Limen Mono NF Cond (icons)
```

### Manual

Each release has four zips: `LimenMono-<version>.zip`, `LimenMonoTerm-<version>.zip`, `LimenMonoNL-<version>.zip`
and `LimenMonoNF-<version>.zip`. Each holds 32 `.ttf` files (both widths, eight weights, upright and italic), the
licence and a notice; Limen Mono NF's notice also lists every icon set and its licence.
No release is published yet; until the first one, [build from source](#build-from-source).

- **macOS:** open the `.ttf` files in Font Book and choose Install, or copy them to `~/Library/Fonts`.
- **Linux:** copy them to `~/.local/share/fonts`, then run `fc-cache -f`.
- **Windows:** select the files, right-click and choose Install.

Restart open apps so they see the new fonts.

### Editors and terminals

Use the family name: `Limen Mono`, `Limen Mono Term`, `Limen Mono NL` or `Limen Mono NF`. Add ` Cond` for the narrow width, for example `Limen Mono Term Cond`.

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
# narrower: font-family = "Limen Mono Term Cond"
# no ligatures: font-feature = -calt
# icons (Powerlevel10k, Starship): font-family = "Limen Mono NF"
```

**Kitty** (`kitty.conf`)

```conf
font_family      Limen Mono Term
bold_font        auto
italic_font      auto
bold_italic_font auto
font_size        14.0
```

**Powerlevel10k / Oh My Zsh:** install Limen Mono NF, set it as the terminal font (Ghostty: `font-family = "Limen Mono NF"`;
VS Code: `"terminal.integrated.fontFamily": "'Limen Mono NF'"`), restart the terminal and run `p10k configure`, so the
wizard sees the icons and sizes its prompt to them. Limen Mono NF is the plain Nerd Font variant, not "Mono": each icon
takes one cell and may overhang into the space after it, as in the MesloLGS NF that Powerlevel10k recommends.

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
glyphs = "!$+;`{}~"
sequences = [
  # arrows
  "->", "=>", "==>", "-->", "<-", "<--", "<==", "<=>", ...
]
```

- `glyphs`: single characters redrawn as JetBrains Mono draws them.
- `sequences`: text that becomes a JetBrains Mono ligature. Any sequence JetBrains Mono ligates can be added; one it does not ligate is skipped with a warning. Longer sequences win over shorter ones, and nothing joins inside a longer run of the same character. JetBrains Mono 2.304 has no ligature for `** += -= *= ~= =~ !~`, so those stay plain.

To add Haskell's `<$>` and `<*>`, append them and rebuild ([build from source](#build-from-source)):

```toml
sequences = [
  # ...
  "<$>", "<*>",
]
```

## Character set

| | |
|---|---|
| Scripts | Basic Latin, Latin-1, Latin Extended-A and -B, Greek, the full Cyrillic block |
| Figures | Dotted zero by default, slashed zero through the `zero` feature |
| Symbols | Arrows, maths operators, box drawing, block elements, Braille and the Powerline separators, all from Iosevka. About 11,000 glyphs per font |
| Metrics | 1000 units per em; cap height 690, x-height 520; cell 600 (Normal) or 540 (Cond); italic angle 12° |
| Weights | Thin 100, ExtraLight 200, Light 300, Regular 400 (drawn at 450), Medium 500, SemiBold 600, Bold 700, ExtraBold 800 |

## How it is built

1. **Compile.** [`tools/build.py`](./tools/build.py) runs Iosevka's own build at a pinned tag with [`private-build-plans.toml`](./private-build-plans.toml). That file holds the Ioskeley-derived letter forms, both widths and every weight, with Iosevka's ligatures switched off.
2. **Transplant.** [`tools/transplant.py`](./tools/transplant.py) shapes each sequence in `ligatures.toml` with the matching weight of JetBrains Mono. It copies the resulting glyphs, scales them to Iosevka's cap height and cell width, and adds one `calt` rule per sequence. No glyph is drawn by hand.
3. **Nerd Fonts.** Limen Mono Term is run through the official [Nerd Fonts patcher](https://github.com/ryanoasis/nerd-fonts) (Docker image pinned by digest, every icon set) and renamed Limen Mono NF.
4. **Package.** The zips and Homebrew casks are written with the real sha256 of each zip.

Exact tool versions are in [`tools/toolchain.lock.json`](./tools/toolchain.lock.json); the full steps and the release flow are in
[docs/BUILD_AND_RELEASE.md](./docs/BUILD_AND_RELEASE.md).

### Build from source

Needs Node 20, ttfautohint, Git and Python 3.11+. A full build takes about 17 minutes in a Linux container.

```sh
python -m venv .venv && .venv/bin/pip install -r tools/requirements.txt
.venv/bin/python tools/build.py all --work-dir .build
python site/subset.py .build/fonts   # subsets the fonts for the site (needs fonttools, brotli, uharfbuzz)
node artwork/capture.mjs             # re-renders the README images from site/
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

**Is Cond a separate font?**
Yes. Each family also comes as a condensed family (540-unit cell instead of 600): `Limen Mono Cond`,
`Limen Mono Term Cond` and `Limen Mono NL Cond`. Its ligatures are JetBrains Mono's, squeezed to the narrower cell.

## Comparison

| | Limen Mono | JetBrains Mono | Iosevka | Berkeley Mono |
|---|---|---|---|---|
| Licence | SIL OFL 1.1 | SIL OFL 1.1 | SIL OFL 1.1 | Commercial (U.S. Graphics Company) |
| Letters | Iosevka, Ioskeley settings | Its own design | Its own design, configurable | Its own design |
| Programming ligatures | JetBrains Mono's, chosen list | Yes | Yes, its own set | See vendor |
| Ligature-free version | Limen Mono NL | JetBrains Mono NL | Yes (separate build) | See vendor |
| Widths | Normal, Cond (condensed) | One | Several (build options) | See vendor |
| Build your own | Yes (`ligatures.toml`, build plans) | Open sources, no build options | Yes, a full build system | See vendor |

Facts about other fonts are from their public pages; check them before you rely on them. Berkeley Mono is a paid,
closed font, so no files or design from it are used here.

## Credits and licence

Limen Mono is licensed under the SIL Open Font License 1.1 ([LICENSE](./LICENSE)). It is built on:

- [Iosevka](https://github.com/be5invis/Iosevka) by Renzhi Li (Belleve Invis), OFL 1.1
- [Ioskeley Mono](https://github.com/ahatem/IoskeleyMono) by Ahmed Hatem, whose design settings shape the letters, OFL 1.1
- [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) by The JetBrains Mono Project Authors, the source of the ligatures and punctuation, OFL 1.1

None of the three reserves a font name. Limen Mono is not affiliated with or endorsed by JetBrains, the Iosevka project or U.S. Graphics.
