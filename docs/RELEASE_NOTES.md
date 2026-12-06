# Release notes

## Unreleased: 0.1.0

First version. Iosevka letters (Ioskeley Mono's design settings) with JetBrains Mono's ligatures and punctuation.

- Families: Signal Mono, Signal Mono Term, Signal Mono NL.
- Eight weights (Thin to ExtraBold), upright and italic, in two widths: Normal (600) and SemiCondensed (540, 90%).
- `ligatures.toml` sets which glyphs and sequences come from JetBrains Mono; any sequence JetBrains Mono ligates can be added (`--ligatures`).
- `tools/build.py package` also writes the Homebrew casks (`dist/*.rb`) with the real sha256 and font list.
- README screenshots for glyphs, weights, widths and a terminal mock-up (`node artwork/capture.mjs`).
- JetBrains shapes: `-> => ==> --> ---> != !== !! == ===` and `! $ + ; \` { }`.
- Regular is drawn at weight 450 (named Regular, class 400); its JetBrains donor is the variable font instanced at 450.
- A full local build (64 fonts) passes the sanitizer and the shaping checks. Not yet released: the GitHub workflow and the Homebrew tap have not run.
