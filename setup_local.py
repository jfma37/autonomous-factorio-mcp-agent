"""Create the local files that are not in git from their .example versions.

It only creates what is missing, so it keeps your own settings and is safe to run again.
"""

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent

for example in [ROOT / ".mcp.json.example", *sorted((ROOT / "config").glob("*.example*"))]:
    target = example.with_name(example.name.replace(".example", ""))
    if target.exists():
        print(f"kept     {target.relative_to(ROOT)}")
    else:
        shutil.copyfile(example, target)
        print(f"created  {target.relative_to(ROOT)}")
