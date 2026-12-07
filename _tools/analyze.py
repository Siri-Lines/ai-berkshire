import os
import re

ROOT = r"D:\Project\ai-berkshire\upstream\skills"
PATS = [
    "TeamCreate",
    "run_in_background",
    "WebSearch",
    "WebFetch",
    "$ARGUMENTS",
    "TaskCreate",
    "TaskUpdate",
    "SendMessage",
    "subagent",
    "Bash",
    ".claude",
    "Claude Code",
    "scripts/",
    "tools/",
    "reports/",
]

for f in sorted(os.listdir(ROOT)):
    text = open(os.path.join(ROOT, f), encoding="utf-8").read()
    hits = [p for p in PATS if re.search(re.escape(p), text)]
    print(f"{f:32s} {len(text):7d}  {hits}")
