# Release and Homebrew

1. Bump `VERSION`, tag `vX.Y.Z`. The workflow builds all weights and attaches the three zips to the release.
2. Fonts are installed through casks in a tap repo, `dyriavin/homebrew-tap`. Copy `packaging/homebrew/font-signal-mono.rb` and `font-signal-mono-term.rb` into its `Casks/` folder, fill `version` and `sha256` from the build output, commit.
3. `brew install --cask dyriavin/tap/font-signal-mono`.

Not yet done: the tap repo, a first release, and a core `homebrew-cask` submission (casks for fonts need a notable, public project).
