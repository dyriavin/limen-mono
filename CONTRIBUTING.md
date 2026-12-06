# Contributing to Limen Mono

Thanks for helping. Limen Mono is a build: Iosevka compiled from `private-build-plans.toml`, then JetBrains Mono's ligatures and punctuation added by `tools/transplant.py` from the list in `ligatures.toml`. Most changes touch one of those three files.

## Reporting

- A glyph looks wrong, clips, or misaligns: open a **Glyph bug** issue with the font file name, the app, and a screenshot.
- You want another JetBrains Mono ligature (`<=`, `|>`, ...): open a **Ligature request**. Only sequences JetBrains Mono itself ligates can be added.
- Letter shapes come from Iosevka. Problems in Iosevka's own drawing belong upstream at https://github.com/be5invis/Iosevka.
- Security issues: see [SECURITY.md](SECURITY.md), not public issues.

## Building and testing

[docs/BUILD_AND_RELEASE.md](docs/BUILD_AND_RELEASE.md) has the full steps. The short version:

```sh
python -m venv .venv && .venv/bin/pip install -r tools/requirements.txt -r tests/requirements.txt
.venv/bin/python -m unittest discover -s tests -p 'test_build.py' -v
.venv/bin/python tools/build.py all --work-dir .build --weights Regular   # smoke build
```

Run `test_transplant.py` too if you change `transplant.py` or `ligatures.toml` (it needs `LIMEN_BASE` and `LIMEN_JB`, see the build doc). A change that alters glyphs should include a before/after screenshot.

## Commit messages: Conventional Commits

Releases are automated, and the next version number is worked out from commit messages, so every commit on `main` must follow [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/):

```
<type>(<optional scope>): <summary>
```

| Type | Use for | Version bump |
|---|---|---|
| `fix`, `perf`, `refactor` | a wrong glyph, a broken ligature, a build bug, internal cleanup | patch |
| `feat` | a new ligature, weight, width or family | minor |
| `feat!` / `fix!` or a `BREAKING CHANGE:` footer | renamed families or files, removed styles, anything that breaks an installed setup | major (minor while the version is 0.x) |
| `docs`, `chore`, `ci`, `test`, `style`, `build` | everything else | no release |

Commits whose subject is not in this format (merge commits included) never trigger a release.

Examples: `fix(transplant): keep the overlap flag on composite glyphs`, `feat(ligatures): add <= and >=`.
Use the format for every commit in a pull request and for its title: a squash merge uses the title as the commit message, and a merge or rebase keeps each commit. Merge commits themselves are ignored by the release script.

## Licence

Limen Mono is under the SIL Open Font License 1.1 ([LICENSE](LICENSE)). By contributing you agree your contribution is released under the same licence. Don't add glyphs or code from fonts under other licences.

## Conduct

This project follows the [Code of Conduct](CODE_OF_CONDUCT.md).
