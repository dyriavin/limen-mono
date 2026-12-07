<!-- The PR title is the squash commit message: use Conventional Commits, e.g. "feat(ligatures): add <=" (see CONTRIBUTING.md). -->

## What and why


## Checks

- [ ] PR title follows Conventional Commits (`feat`, `fix`, `docs`, ...; `!` for breaking)
- [ ] `python -m unittest discover -s tests -p 'test_build.py'` passes
- [ ] Glyph or ligature change: `test_transplant.py` run and a before/after screenshot attached
- [ ] No glyphs or code from sources outside the SIL Open Font License 1.1
