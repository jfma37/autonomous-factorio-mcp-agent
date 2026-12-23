"""Tests for .githooks/pre-commit in a repository of their own. They need git, but no Docker."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BOM = "\ufeff"


class PreCommit(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(folder.cleanup)
        config = Path(folder.name) / "gitconfig"  # instead of your own git settings
        config.write_text("[user]\nname = test\nemail = test@example.com\n")
        self.env = {**os.environ, "GIT_CONFIG_GLOBAL": str(config), "GIT_CONFIG_NOSYSTEM": "1"}

        self.clone = Path(folder.name).resolve() / "clone"
        shutil.copytree(REPO / ".githooks", self.clone / ".githooks")
        for name in ("setup_local.py", ".mcp.json.example"):
            shutil.copy(REPO / name, self.clone)
        self.run_in_clone("git", "init")

    def run_in_clone(self, *command):
        return subprocess.run(
            command, cwd=self.clone, env=self.env, capture_output=True, text=True, encoding="utf-8"
        )

    def test_a_byte_order_mark_stops_the_commit(self):
        self.run_in_clone(sys.executable, "setup_local.py")
        notes, picture = self.clone / "notes.md", self.clone / "picture.png"
        notes.write_text(f"{BOM}notes", encoding="utf-8")
        picture.write_bytes(b"\x89PNG\0" + BOM.encode())  # part of the picture, not a mark
        self.run_in_clone("git", "add", "notes.md", "picture.png")
        commit = self.run_in_clone("git", "commit", "-m", "with a mark")
        self.assertEqual(commit.returncode, 1, commit.stderr)
        self.assertIn("notes.md", commit.stderr)
        self.assertNotIn("picture.png", commit.stderr)

        notes.write_text("notes", encoding="utf-8")
        self.run_in_clone("git", "add", "notes.md")
        commit = self.run_in_clone("git", "commit", "-m", "without it")
        self.assertEqual(commit.returncode, 0, commit.stderr)

    def test_setup_keeps_hooks_of_your_own(self):
        own = self.clone / ".git" / "hooks" / "post-commit"
        own.parent.mkdir(exist_ok=True)
        own.write_text("#!/bin/sh\n")
        setup = self.run_in_clone(sys.executable, "setup_local.py")
        self.assertIn("your own git hooks", setup.stdout)
        self.assertEqual(self.run_in_clone("git", "config", "core.hooksPath").stdout, "")


if __name__ == "__main__":
    unittest.main()
