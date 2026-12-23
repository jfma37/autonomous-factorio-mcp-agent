"""Create the local files that are not in git from their .example versions.

It only creates what is missing, so it keeps your own settings and is safe to run again.
It also lets git run .githooks/pre-commit, unless this clone has hooks of its own.
"""

import secrets
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent

for example in [ROOT / ".mcp.json.example", *sorted((ROOT / "config").glob("*.example*"))]:
    target = example.with_name(example.name.replace(".example", ""))
    if target.exists():
        print(f"kept     {target.relative_to(ROOT)}")
        continue
    content = example.read_bytes()
    if target.name == "rconpw":
        content = secrets.token_hex(16).encode()  # everyone knows the example password
    target.write_bytes(content)
    print(f"created  {target.relative_to(ROOT)}")


def git(*args):
    return subprocess.run(
        ["git", *args], cwd=ROOT, check=True, capture_output=True, text=True
    ).stdout.strip()


if (ROOT / ".git").exists():
    hooks = ROOT / git("rev-parse", "--git-path", "hooks")
    if hooks != ROOT / ".githooks" and any(file.suffix != ".sample" for file in hooks.glob("*")):
        print(f"kept     your own git hooks in {hooks}, so .githooks/pre-commit does not run")
    else:
        git("config", "core.hooksPath", ".githooks")
        print("on       .githooks/pre-commit")
