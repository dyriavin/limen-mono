# Licensing audit

Checked 2026-12-06 against the upstream versions pinned in `tools/toolchain.lock.json` (Iosevka v34.4.0, JetBrains Mono v2.304) and Ioskeley Mono `main`.

## Upstream licences

| Project | Licence file | Copyright line | Reserved Font Name |
|---|---|---|---|
| Iosevka v34.4.0 | `LICENSE.md` | Copyright (c) 2015-2026, Renzhi Li (aka. Belleve Invis, belleve@typeof.net) | none |
| JetBrains Mono v2.304 | `OFL.txt` | Copyright 2020 The JetBrains Mono Project Authors (https://github.com/JetBrains/JetBrainsMono) | none |
| Ioskeley Mono (main) | `LICENSE` | Copyright (c) 2015-2026, Renzhi Li ...; Copyright (c) 2025, Ahmed Hatem (https://github.com/ahatem) | none |

All three are SIL OFL 1.1. None declares a Reserved Font Name (no "with Reserved Font Name ..." after the copyright lines), so OFL condition 3 places no restriction on the name; "Limen Mono" also contains neither "Iosevka" nor "JetBrains Mono".

## Our LICENSE

- Carries all four copyright lines (Iosevka, Ioskeley Mono, JetBrains Mono, Limen Mono): correct.
- The licence body is word-for-word the OFL 1.1 text as shipped by JetBrains Mono (compared after normalising whitespace and markup).
- The five conditions were all numbered "1." (a Markdown list artefact copied from Ioskeley Mono). Renumbered 1-5 for plain-text readers; no wording changed.

## OFL conditions for a Modified Version

| Condition | Status |
|---|---|
| 1. Not sold by itself | Met: free release only. |
| 2. Each copy contains the copyright notice and the licence | Met by the zips: `tools/build.py package` writes `LICENSE` into every zip. The Homebrew casks install only the fonts, so a cask install relies on the copyright and licence held in each font's name table (see below). |
| 3. No Reserved Font Name | Met: no upstream reserves a name. |
| 4. No use of authors' names to promote | Met in README and docs (credit only). Name table: see below. |
| 5. Same licence | Met: OFL 1.1, `license: OFL-1.1` in CITATION.cff. |

## Name table of built fonts

**Before the fix** (a pre-rename build, `SignalMonoTerm-Regular.ttf` and `-BoldItalic.ttf`), the fonts kept Iosevka's defaults from `params/parameters.toml` at v34.4.0: ID0 credited only Renzhi Li, ID5 was Iosevka's `Version 34.4.0`, ID8/9 were "Belleve Invis", and ID10 was Iosevka's own description. That presented a Modified Version as the Iosevka author's work (condition 4 risk) and left out the JetBrains Mono copyright, even though its outlines are in the font.

**After the fix** (NAMING's post-pass in `tools/transplant.py` on `feat/naming`), checked with fontTools on the local full build (`signal-mono-out/fonts/LimenMono-Regular.ttf` and `LimenMonoNL-Regular.ttf`, version 0.1.0):

| ID | Value | Verdict |
|---|---|---|
| 0 copyright | `Copyright 2015-2026 Renzhi Li (Iosevka); 2025 Ahmed Hatem (Ioskeley Mono); 2020 The JetBrains Mono Project Authors (JetBrains Mono); 2026 Alexander Dyriavin (Limen Mono)` | OK |
| 1 / 4 / 6 | `Limen Mono` / `Limen Mono Regular` / `LimenMono-Regular` (NL: `Limen Mono NL`, ...) | OK |
| 5 version | `Version 0.1.0` | OK |
| 8 manufacturer | `Alexander Dyriavin` | OK |
| 9 designer | `Alexander Dyriavin, based on Iosevka by Renzhi Li and JetBrains Mono by The JetBrains Mono Project Authors` | OK (credit only, allowed by condition 4) |
| 10 description | `Limen Mono: Iosevka with JetBrains Mono ligatures. A Modified Version of Iosevka and JetBrains Mono under OFL 1.1.` | OK. NL fonts carry their own: `Limen Mono NL: Limen Mono's letters without ligatures. A Modified Version of Iosevka under OFL 1.1.` (verified after the rebuild) |
| 11 vendor URL | `https://github.com/dyriavin/limen-mono` | OK |
| 13 licence | OFL 1.1 text | OK |
| 14 licence URL | `https://openfontlicense.org/` | OK |

## NOTICE

`NOTICE` (written on `feat/naming`, shipped in every zip) audited: lists Iosevka, Ioskeley Mono and JetBrains Mono with copyright lines and URLs, states OFL 1.1 with the full text in LICENSE, no Reserved Font Names, no endorsement, and the Limen Mono copyright. Consistent with LICENSE and the upstream files; no changes needed.

## Limen Mono NF icons

Checked against the licence files inside the pinned `nerdfonts/patcher` image (`/nerd/src/glyphs/*`), each upstream repo's licence (GitHub API) and Nerd Fonts' `license-audit.md`:

| Icon set | Licence | Note |
|---|---|---|
| Nerd Fonts patcher, Powerline Extra | MIT (Ryan L McIntyre) | |
| Seti-UI, Devicons, Font Awesome Extension, Octicons, IEC Power Symbols, Powerline Symbols, Hack extra glyphs | MIT | the audit's "Free License" for Powerline Symbols is MIT upstream |
| Font Awesome Free 6.5.1 | icons CC BY 4.0, font files OFL 1.1 with RFN "Font Awesome" | attribution and licence link in NOTICE |
| Codicons | CC BY 4.0 (Microsoft) | attribution, licence link, and the note that icons were scaled |
| Material Design Icons | Apache 2.0 (Pictogrammers) | licence text in NOTICE; upstream has no NOTICE file to carry |
| Pomicons | OFL 1.1 with RFN "Pomicons" | |
| Weather Icons | OFL 1.1 | upstream's copyright line is the unfilled OFL template |
| Font Logos | the Unlicense (the audit says "unlicensed") | the logos are trademarks of their owners |

Every set may be redistributed inside a font. No family name uses a Reserved Font Name. Limen Mono NF is a font under OFL 1.1 that contains icons under these licences, like Nerd Fonts' own releases; its zip's `NOTICE` (`packaging/nerd-font/NOTICE`) lists each set with its copyright line and carries the MIT and Apache 2.0 texts, and `LICENSE` carries OFL 1.1.

## Name search

### "Signal Mono" (the working name): collision, dropped

Searched 2026-12-06. **"Signal Mono" is an existing commercial typeface**: Production Type (Paris), designed by Emmanuel Besse (Cyrillic by Hugues Gentile), released 2019-09-03, eight styles, sold from EUR 70 per style. Same category (monospace), same family name, and very likely the same PostScript and file names (`SignalMono-Regular`, ...), so the two would clash in font menus, CSS and PDF embedding, with a trademark or passing-off risk on top.

- https://productiontype.com/font/signal/signal-mono
- https://type.today/en/signal_mono
- https://fontsinuse.com/typefaces/142608/signal-mono
- https://www.behance.net/gallery/106523805/Signal-Mono

The owner renamed the project to **Limen Mono** on 2026-12-06 (repo `dyriavin/limen-mono`).

### "Limen Mono"

Searched 2026-12-06 for "Limen Mono", `limen-mono`, and "Limen" alone in fonts.

| Where | How | Result |
|---|---|---|
| Web | WebSearch `"Limen Mono" font` | No font of that name. Nearest names: Lenia Mono (Lettertype Studio, commercial coding font), Latin Modern Mono, Limoen (Hanoded). |
| Type foundries / MyFonts | WebSearch `site:myfonts.com Limen`, `"Limen" typeface` | **"Dargon Limen"**: one style of the Dargon family (TypeTogether, designer Anne Dauphine Borione, commercial), https://fonts.ilovetypography.com/fonts/typetogether/dargon-limen . It is a style name inside the "Dargon" family, not a family called Limen, and not monospace. Also similar but different: Limes, Limine, Limon, Lime (TypeType). MyFonts' own search page renders client-side and could not be read directly. |
| Free-font sites | WebSearch | "Print Limen 1" on FontHero (https://fonthero.com/fonts/ftzbdfspdefyzc): a narrow display font, designer and licence not stated. Different family name. |
| GitHub repos | `gh search repos "limen mono"`, `limen font` | Only `dyriavin/limen-mono`. `Scanzifarm/limen-brand-kit` is the brand kit of "LIMEN", an Italian rental-management company (uses the Manrope font, not a typeface called Limen). |
| GitHub code | `gh search code '"Limen Mono"'` | no results |
| Google Fonts | `fonts.google.com/metadata/fonts` filtered for "limen" | none |
| Fontsource / npm | `api.fontsource.org/v1/fonts/limen-mono` 404, `@fontsource/limen-mono` 404 | none. npm has unrelated `limen*` packages (auth, payments, MCP tools), none fonts. |
| Homebrew casks | `brew search --cask limen` | none (only fuzzy match `lumen`); `font-limen-mono` is free |
| Trademarks | WebSearch (EUIPO / USPTO) | No LIMEN mark for fonts or software (class 9/42) found. Found: USPTO serial 77164620 "LIMEN" for a lemon liqueur (class 33), EUIPO 017894992 "LIMENAMICS" (lighting). The EUIPO eSearch and USPTO search systems were not queried directly, so this is not a clearance. |

Verdict: no font family named "Limen Mono" or "Limen" was found; "Limen" appears only as a style name (Dargon Limen) and in an unrelated display font (Print Limen 1). Low collision risk for font menus. Not legal advice; a professional trademark search is the owner's call before any commercial use.
