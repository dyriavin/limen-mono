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

Checked on real built fonts (`SignalMonoTerm-Regular.ttf`, `SignalMonoTerm-BoldItalic.ttf` from a full build made before the rename, installed in `~/Library/Fonts`) with fontTools. These values come from Iosevka's defaults (`params/parameters.toml` at v34.4.0); `tools/transplant.py` rewrites only IDs 1, 3, 4, 6, 16, 18, 21.

| ID | Value | Verdict |
|---|---|---|
| 0 copyright | `Copyright 2015-2026, Renzhi Li (aka. Belleve Invis, belleve@typeof.net).` | **Incomplete**: no JetBrains Mono, Ioskeley Mono or Limen Mono line, although JetBrains Mono outlines are in the font. |
| 1/16 family | `Signal Mono Term` (pre-rename build) | OK; set by `transplant.py` |
| 5 version | `Version 34.4.0; ttfautohint (v1.8.3)` | **Wrong**: Iosevka's version, not `VERSION`. |
| 8 manufacturer, 9 designer | `Belleve Invis` | **Fix**: presents a Modified Version as Belleve Invis's work (condition 4 risk). |
| 10 description | Iosevka's own ("Spatial efficient monospace font family ... http://be5invis.github.io/Iosevka") | **Fix**: describes Iosevka, not this font. |
| 11/12 URLs | empty | Optional. |
| 13 licence | OFL 1.1 text | OK |
| 14 licence URL | `https://openfontlicense.org/` | OK |

**Status:** fixed on `feat/naming` (`tools/transplant.py` post-pass on all fonts, NL included): ID0 lists all four copyright holders, ID5 = `Version <VERSION>`, ID8/9 = Alexander Dyriavin (9 credits Iosevka and JetBrains Mono), ID10 = a Limen Mono description stating it is a Modified Version under OFL 1.1, ID11 = the repo URL. Not re-checked here on a font built from that branch.

The audit's original suggestion was to set `namingOverride` in both plans of `private-build-plans.toml` (Iosevka reads `copyright`, `manufacturer`, `designer`, `description`, `urlVendor`, `license`, `licenseURL`, `version` from it; see `packages/font/src/naming/index.mjs`), for example:

```toml
namingOverride.copyright = "Copyright 2015-2026 Renzhi Li (Iosevka); 2025 Ahmed Hatem (Ioskeley Mono); 2020 The JetBrains Mono Project Authors; 2026 Alexander Dyriavin (Limen Mono)"
namingOverride.manufacturer = "Alexander Dyriavin"
namingOverride.designer = "Alexander Dyriavin, based on Iosevka (Belleve Invis) and JetBrains Mono"
namingOverride.description = "Limen Mono: Iosevka with JetBrains Mono ligatures and punctuation. Modified Version under the SIL Open Font License 1.1."
namingOverride.urlVendor = "https://github.com/dyriavin/limen-mono"
```

## NOTICE

`NOTICE` (written on `feat/naming`, shipped in every zip) audited: lists Iosevka, Ioskeley Mono and JetBrains Mono with copyright lines and URLs, states OFL 1.1 with the full text in LICENSE, no Reserved Font Names, no endorsement, and the Limen Mono copyright. Consistent with LICENSE and the upstream files; no changes needed.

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
