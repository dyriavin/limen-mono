import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import release  # noqa: E402


def c(*subjects):
    return [(s, "") for s in subjects]


class Bump(unittest.TestCase):
    def test_feat_minor(self):
        self.assertEqual(release.bump("1.2.3", c("fix: a", "feat(ui): b")), "1.3.0")

    def test_fix_perf_refactor_patch(self):
        for t in ("fix", "perf", "refactor"):
            self.assertEqual(release.bump("1.2.3", c(f"{t}: x")), "1.2.4")

    def test_no_release(self):
        self.assertIsNone(release.bump("1.2.3", c("docs: a", "chore: b", "ci: c", "test: d", "style: e", "build: f", "Merge stuff")))
        self.assertIsNone(release.bump("1.2.3", []))

    def test_breaking_major(self):
        self.assertEqual(release.bump("1.2.3", c("feat!: drop x")), "2.0.0")
        self.assertEqual(release.bump("1.2.3", [("fix: y", "body\n\nBREAKING CHANGE: gone")]), "2.0.0")

    def test_breaking_at_zero_is_minor(self):
        self.assertEqual(release.bump("0.1.4", c("refactor(build)!: rename")), "0.2.0")
        self.assertEqual(release.bump("0.1.4", c("feat: x")), "0.2.0")
        self.assertEqual(release.bump("0.1.4", c("fix: x")), "0.1.5")

    def test_breaking_footer_must_be_a_footer(self):
        self.assertIsNone(release.bump("1.0.0", [("docs: explain", "mentions BREAKING CHANGE inline")]))


class Changelog(unittest.TestCase):
    def test_section_groups(self):
        sec = release.section("0.2.0", "2026-12-06", c("feat: wide", "fix(cask): sha", "docs: readme", "feat!: rename", "nonsense"))
        self.assertEqual(sec, "## [0.2.0] - 2026-12-06\n\n### Breaking changes\n\n- rename\n\n### Features\n\n- wide\n\n### Fixes\n\n- sha\n")

    def test_prepend_to_seed_and_existing(self):
        seed = "# Changelog\n\nIntro.\n"
        one = release.prepend(seed, "## [0.1.0] - d\n\n- a\n")
        self.assertEqual(one, "# Changelog\n\nIntro.\n\n## [0.1.0] - d\n\n- a\n")
        two = release.prepend(one, "## [0.2.0] - e\n\n- b\n")
        self.assertEqual(two, "# Changelog\n\nIntro.\n\n## [0.2.0] - e\n\n- b\n\n## [0.1.0] - d\n\n- a\n")


if __name__ == "__main__":
    unittest.main()
