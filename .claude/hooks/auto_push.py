"""Claude Code Stop hook: commit the progress notes and push them to GitHub.

Opt-in: copy the hook from .claude/settings.local.json.example into your own
.claude/settings.local.json. It only runs while BRANCH is checked out and only commits
TARGETS. The push sends BRANCH as it is, so commits of your own on it go along.
"""

import os
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

BRANCH = "main"
TARGETS = ["log.md", "TODO.md", "notes", "bugs", "references", "CLAUDE.md"]
TIMEOUT = 30  # seconds one git command may take

repo_root = Path(__file__).resolve().parents[2]
log_file = repo_root / ".claude" / "hooks" / "auto_push.log"


def git(*args):
    """Run git without prompts and with a time limit. Returns what it printed."""
    # Files instead of pipes: on Windows a timeout can't end the read from a pipe that a
    # helper process of git still holds open, so a stalled push would hang the hook.
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        result = subprocess.run(
            ["git", *args],
            cwd=repo_root,
            env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never"},
            stdin=subprocess.DEVNULL,
            stdout=out,
            stderr=err,
            timeout=TIMEOUT,
        )
        out.seek(0)
        err.seek(0)
        if result.returncode != 0:
            message = err.read() or out.read()
            raise RuntimeError(f"git {args[0]}: {message.decode(errors='replace').strip()}")
        return out.read().decode(errors="replace").strip()


def main():
    if git("branch", "--show-current") != BRANCH:
        return

    targets = [target for target in TARGETS if (repo_root / target).exists()]
    if targets:
        git("add", "--", *targets)
        staged = git("diff", "--cached", "--name-only", "--no-renames", "-z", "--", *targets)
        if staged:
            # Naming the files leaves everything else you have staged out of the commit.
            message = f"Auto-save progress ({datetime.now():%Y-%m-%d %H:%M})"
            git("commit", "-m", message, "--", *staged.strip("\0").split("\0"))

    # Not only after a commit: an earlier push may have failed.
    if git("rev-list", "--count", f"origin/{BRANCH}..HEAD") != "0":
        git("push", "origin", BRANCH)


try:
    main()
except Exception as error:
    with log_file.open("a", encoding="utf-8") as log:
        log.write(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {error}\n")
    # Exit code 1 shows the message to you. Code 2 would tell Claude to keep working.
    print(f"auto_push failed, nothing is lost locally. {error}", file=sys.stderr)
    sys.exit(1)
