# Signal Mono

A programming typeface built from [Iosevka](https://github.com/be5invis/Iosevka) with
[JetBrains Mono](https://github.com/JetBrains/JetBrainsMono)'s ligatures and punctuation.
Based on [Ioskeley Mono](https://github.com/ahatem/IoskeleyMono)'s design settings.
Open source under the SIL Open Font License 1.1.

Why: Iosevka's compact letters, with arrows (`=> -> ==> ---> !=`), `!!`, `$ + ; \` {}` drawn the JetBrains way.

## Families

| Family | Use |
|---|---|
| Signal Mono | editors and apps |
| Signal Mono Term | terminals (Ghostty, kitty): fixed-width arrows and box drawing |
| Signal Mono NL | no ligatures at all (Xcode and other apps that cannot turn them off) |

Eight weights (Thin to ExtraBold), upright and italic.

## Install

```sh
brew install --cask dyriavin/tap/font-signal-mono        # or font-signal-mono-term
```

Or unzip a release into `~/Library/Fonts` (macOS) or `~/.local/share/fonts` (Linux).
The Homebrew tap and release are not published yet: see [docs/RELEASE.md](docs/RELEASE.md).

## Build

Needs Node 20, ttfautohint, Python 3.11+. See [docs/BUILD.md](docs/BUILD.md).

```sh
python -m venv .venv && .venv/bin/pip install -r tools/requirements.txt
.venv/bin/python tools/build.py all --work-dir .build
```

## Credits and licence

Iosevka (Renzhi Li), Ioskeley Mono (Ahmed Hatem), JetBrains Mono (The JetBrains Mono Project Authors).
All OFL 1.1, none with a Reserved Font Name. See [LICENSE](LICENSE).
