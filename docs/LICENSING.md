# Licensing audit

Checked 2026-12-06 against the upstream versions pinned in `tools/toolchain.lock.json` (Iosevka v34.4.0, JetBrains Mono v2.304) and Ioskeley Mono `main`.

## Upstream licences

| Project | Licence file | Copyright line | Reserved Font Name |
|---|---|---|---|
| Iosevka v34.4.0 | `LICENSE.md` | Copyright (c) 2015-2026, Renzhi Li (aka. Belleve Invis, belleve@typeof.net) | none |
| JetBrains Mono v2.304 | `OFL.txt` | Copyright 2020 The JetBrains Mono Project Authors (https://github.com/JetBrains/JetBrainsMono) | none |
| Ioskeley Mono (main) | `LICENSE` | Copyright (c) 2015-2026, Renzhi Li ...; Copyright (c) 2025, Ahmed Hatem (https://github.com/ahatem) | none |

All three are SIL OFL 1.1. None declares a Reserved Font Name (no "with Reserved Font Name ..." after the copyright lines), so OFL condition 3 places no restriction on the name; "Signal Mono" also contains neither "Iosevka" nor "JetBrains Mono".

## Our LICENSE

- Carries all four copyright lines (Iosevka, Ioskeley Mono, JetBrains Mono, Signal Mono): correct.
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

Checked on real built fonts (`SignalMonoTerm-Regular.ttf`, `SignalMonoTerm-BoldItalic.ttf` from a full build installed in `~/Library/Fonts`) with fontTools. These values come from Iosevka's defaults (`params/parameters.toml` at v34.4.0); `tools/transplant.py` rewrites only IDs 1, 3, 4, 6, 16, 18, 21.

| ID | Value | Verdict |
|---|---|---|
| 0 copyright | `Copyright 2015-2026, Renzhi Li (aka. Belleve Invis, belleve@typeof.net).` | **Incomplete**: no JetBrains Mono, Ioskeley Mono or Signal Mono line, although JetBrains Mono outlines are in the font. |
| 1/16 family | `Signal Mono Term` | OK |
| 5 version | `Version 34.4.0; ttfautohint (v1.8.3)` | **Wrong**: Iosevka's version, not `VERSION`. |
| 8 manufacturer, 9 designer | `Belleve Invis` | **Fix**: presents a Modified Version as Belleve Invis's work (condition 4 risk). |
| 10 description | Iosevka's own ("Spatial efficient monospace font family ... http://be5invis.github.io/Iosevka") | **Fix**: describes Iosevka, not this font. |
| 11/12 URLs | empty | Optional. |
| 13 licence | OFL 1.1 text | OK |
| 14 licence URL | `https://openfontlicense.org/` | OK |

Fix (NAMING lane, told): set `namingOverride` in both plans of `private-build-plans.toml` (Iosevka reads `copyright`, `manufacturer`, `designer`, `description`, `urlVendor`, `license`, `licenseURL`, `version` from it; see `packages/font/src/naming/index.mjs`), for example:

```toml
namingOverride.copyright = "Copyright 2015-2026 Renzhi Li (Iosevka); 2025 Ahmed Hatem (Ioskeley Mono); 2020 The JetBrains Mono Project Authors; 2026 Alexander Dyriavin (Signal Mono)"
namingOverride.manufacturer = "Alexander Dyriavin"
namingOverride.designer = "Alexander Dyriavin, based on Iosevka (Belleve Invis) and JetBrains Mono"
namingOverride.description = "Signal Mono: Iosevka with JetBrains Mono ligatures and punctuation. Modified Version under the SIL Open Font License 1.1."
namingOverride.urlVendor = "https://github.com/dyriavin/signal-mono"
```

## Name search

Searched 2026-12-06 for "Signal Mono" (also `signal-mono`, `signalmono`).

**Collision found: "Signal Mono" is an existing commercial typeface.**

- Production Type (Paris), designed by Emmanuel Besse (Cyrillic by Hugues Gentile), released 2019-09-03, eight styles (ExtraLight to Bold, with italics), sold from EUR 70 per style.
  - https://productiontype.com/font/signal/signal-mono
  - https://type.today/en/signal_mono
  - https://fontsinuse.com/typefaces/142608/signal-mono
  - https://www.behance.net/gallery/106523805/Signal-Mono
- It is the same category (monospace) and the same family name. Our PostScript and file names (`SignalMono-Regular`, `SignalMono-Bold`, ...) would very likely match theirs too, so with both installed the OS font menu, CSS `font-family` and PDF embedding may pick the wrong font. No trademark notice was found on the foundry page, but a registered or unregistered mark cannot be ruled out. Treat as a real conflict until the owner decides.

No collision found:

| Where | How | Result |
|---|---|---|
| GitHub repos | `gh search repos "signal mono"`, `signal-mono`, `signalmono` | Only `dyriavin/signal-mono` is a font; others are unrelated (SignalR, audio, mono-repos). `maile456/MonoSignal` is a UI skill, not a font. |
| GitHub code | `gh search code '"Signal Mono"'` | Mentions in other projects: CSS stacks and pickers that use "Signal Mono" as a label, including `abhishekhsingh/abhishekhsingh.github.io` (Geist Mono aliased as "Signal Mono") and `Ihor-Zakharov/ce-knu-site` (self-hosted `SignalMono-*.woff2`, source unknown). No other open font project. |
| Google Fonts | `fonts.google.com/metadata/fonts` filtered for "signal" | none |
| Fontsource / npm | `api.fontsource.org/v1/fonts/signal-mono` 404, `@fontsource/signal-mono` 404, npm search | none |
| Homebrew casks | `brew search --cask signal`, formulae.brew.sh `cask.json` | `signal`, `signal@beta` (messenger), `clock-signal`, `greensignal`; `font-signal-mono` is free |
| MyFonts | `myfonts.com/search?query=signal mono` | Not verifiable: results render client-side and the fetch returned no listings. The Production Type family is the one sold through the foundry and type.today. |
| Web | WebSearch "Signal Mono" font | Only the Production Type family (plus download mirrors of it). |

### What a rename would touch

If the owner renames, swap these strings (`git grep -n -E 'Signal Mono|SignalMono|signal-mono|signal_mono'`):

- Family names: `private-build-plans.toml` (`Signal Mono NL`, `Signal Mono Term NL`, plan names `SignalMonoNL`, `SignalMonoTermNL`), `tools/build.py` (`PLANS`, `CASKS`, zip names), `tools/transplant.py` (default `--family`, docstrings).
- Packaging: `packaging/homebrew/cask.rb.in` (repo URL), cask tokens `font-signal-mono`, `font-signal-mono-term`, the tap's `Casks/*.rb` and README.
- Tests: `tests/test_build.py`, `tests/test_transplant.py`.
- Docs and art: `README.md`, `docs/BUILD_AND_RELEASE.md`, `docs/RELEASE_NOTES.md`, `docs/CREDITS.md`, `docs/PR_NOTES.md`, this file, `CONTRIBUTING.md`, `CITATION.cff`, `.github/ISSUE_TEMPLATE/*.yml`, `artwork/readme.html`, `artwork/capture.mjs`, `assets/readme/*.png` (re-render).
- `LICENSE` (the "(Signal Mono)" copyright line), `ligatures.toml` (comment), `.github/workflows/build.yml` (artifact name), plus files the CI and NAMING branches add (CHANGELOG, release script, NOTICE).
- GitHub repo name `dyriavin/signal-mono` (every URL above).
