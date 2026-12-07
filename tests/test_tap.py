import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "tap.sh"
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True, env=ENV).stdout


class Tap(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.bare = self.dir / "tap.git"
        git("init", "-q", "--bare", "-b", "main", str(self.bare))
        seed = self.dir / "seed"
        git("clone", "-q", str(self.bare), str(seed))
        git("-C", str(seed), "commit", "-q", "--allow-empty", "-m", "init")
        git("-C", str(seed), "push", "-q", "origin", "HEAD:main")
        self.casks = self.dir / "dist"
        self.casks.mkdir()
        (self.casks / "a.rb").write_text("v1\n")

    def tap(self, *args, **extra):
        env = {**ENV, "TAP_URL": self.bare.as_uri(), **extra}
        return subprocess.run(["bash", str(SCRIPT), *args], capture_output=True, text=True, env=env)

    def commits(self):
        return int(git("-C", str(self.bare), "rev-list", "--count", "main"))

    def test_check_changes_nothing(self):
        self.assertEqual(self.tap("check").returncode, 0)
        self.assertEqual(self.commits(), 1)

    def test_update_then_noop(self):
        r = self.tap("update", "0.1.0", str(self.casks))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(git("-C", str(self.bare), "show", "main:Casks/a.rb"), "v1\n")
        r = self.tap("update", "0.1.0", str(self.casks))
        self.assertIn("casks unchanged", r.stdout)
        self.assertEqual(self.commits(), 2)

    def test_refused_push_says_how_to_fix(self):
        # a receive-pack that refuses, as GitHub does for a read-only token
        cfg = str(self.dir / "cfg")
        git("config", "--file", cfg, "remote.origin.receivepack", "false")
        r = self.tap("check", GIT_CONFIG_GLOBAL=cfg)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("Contents: Read and write", r.stdout)


if __name__ == "__main__":
    unittest.main()
