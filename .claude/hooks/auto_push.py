import subprocess
import sys
from datetime import datetime
from pathlib import Path

repo_root = Path(__file__).resolve().parents[2]
log_file = repo_root / ".claude" / "hooks" / "auto_push.log"
targets = ["log.md", "TODO.md", "notes", "bugs", "references", "CLAUDE.md"]


def log(msg):
    with log_file.open("a", encoding="utf-8") as f:
        f.write(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {msg}\n")


def git(*args):
    return subprocess.run(["git", *args], cwd=repo_root, text=True, capture_output=True)


def main():
    existing = [t for t in targets if (repo_root / t).exists()]
    if existing:
        git("add", *existing)
        if git("status", "--porcelain").stdout.strip():
            ts = datetime.now().strftime("%Y-%m-%d %H:%M")
            r = git("commit", "-m", f"Auto-save progress ({ts})")
            if r.returncode != 0:
                log(f"commit failed: {r.stderr.strip() or r.stdout.strip()}")

    # Always try to push: earlier commits may still be unpushed after a failure.
    ahead = git("rev-list", "--count", "origin/main..HEAD").stdout.strip()
    r = git("push", "origin", "main")
    if r.returncode == 0:
        return
    # Most likely cause: remote has commits we do not (e.g. README edited on GitHub).
    log(f"push rejected (ahead={ahead}): {r.stderr.strip()[-300:]}")
    pull = git("pull", "--rebase", "--autostash", "origin", "main")
    if pull.returncode != 0:
        git("rebase", "--abort")
        log(f"pull --rebase failed, needs manual fix: {pull.stderr.strip()[-300:]}")
        print("auto_push: pull --rebase failed; see .claude/hooks/auto_push.log", file=sys.stderr)
        return
    r = git("push", "origin", "main")
    if r.returncode != 0:
        log(f"push failed after rebase: {r.stderr.strip()[-300:]}")
        print("auto_push: push failed; see .claude/hooks/auto_push.log", file=sys.stderr)
    else:
        log("push ok after rebase")


try:
    main()
except Exception as exc:  # never break the session on hook errors
    log(f"hook error: {exc!r}")
