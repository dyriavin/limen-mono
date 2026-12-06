# Build

`tools/build.py` is the whole pipeline. It runs Iosevka's own build, then adds JetBrains Mono's glyphs, then zips.

| Step | Does |
|---|---|
| `compile` | clones Iosevka at the tag in `tools/toolchain.lock.json`, checks the commit, copies `private-build-plans.toml`, runs `npm install` and `npm run build -- ttf::SignalMonoNL ttf::SignalMonoTermNL` |
| `transplant` | for each compiled font, `tools/transplant.py` takes the same-weight JetBrains Mono (downloaded once, sha256 checked) and writes the Signal Mono / Signal Mono Term font |
| `package` | writes `dist/SignalMono-<version>.zip`, `SignalMonoTerm-…`, `SignalMonoNL-…` with the licence, and prints each sha256 |

`--weights Regular,Bold` builds a subset (smoke test, not a release). A work directory must be new for `package`.

## What the transplant does

JetBrains Mono draws a ligature as blank cells plus one wide glyph in the last cell. `transplant.py` copies those glyphs (and `! $ + ; \` { }`), scales them vertically to Iosevka's cap height (690/730), and adds one chained `calt` rule per sequence, longest first. Iosevka's own ligatures are switched off in the plan, so nothing competes.

Sequences today: `-> => ==> --> ---> != !== !! == ===`. Add more in `SEQUENCES` in `tools/transplant.py`.

## Tests

```sh
python -m pip install -r tests/requirements.txt
SIGNAL_BASE=<SignalMonoNL-Regular.ttf> SIGNAL_JB=<JetBrainsMono-Regular.ttf> python -m unittest discover -s tests -v
```

Checks the shaped output (blank cells then the wide glyph, every cell 600 wide, longest match wins) and that Chrome's font sanitizer (`ots`) accepts the file. Skipped when the two env vars are unset.

## Verified

A smoke build (Regular + Italic, Docker, Node 20, Debian bookworm) ran end to end: compile, transplant, package, and the transplanted fonts pass the sanitizer and the tests. A full eight-weight build and the GitHub workflow have not been run yet.

## Known limits

- One width (600). JetBrains Mono has no semi-condensed donor.
- Only the sequences listed above get JetBrains' shapes; the other ligatures are plain until added.
- Italic uses JetBrains' italic outlines on Iosevka's italic angle (11.8° vs 9°).
