import subprocess
from datetime import datetime
from pathlib import Path

repo_root = Path(__file__).resolve().parents[2]
targets = ["log.md", "TODO.md", "notes", "bugs", "references", "CLAUDE.md"]
existing = [t for t in targets if (repo_root / t).exists()]

if existing:
    subprocess.run(["git", "add", *existing], cwd=repo_root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    status = subprocess.check_output(["git", "status", "--porcelain"], cwd=repo_root, text=True).strip()
    if status:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        subprocess.run(["git", "commit", "-m", f"Auto-save progress ({timestamp})"], cwd=repo_root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["git", "push", "origin", "main"], cwd=repo_root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
