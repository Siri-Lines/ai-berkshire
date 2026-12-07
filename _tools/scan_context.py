import os
import re

ROOT = r"D:\Project\ai-berkshire\upstream\skills"
PATS = [
    r"TeamCreate",
    r"run_in_background",
    r"WebSearch",
    r"WebFetch",
    r"\$ARGUMENTS",
    r"TaskCreate",
    r"SendMessage",
    r"subagent",
    r"\.claude",
    r"python3? ",
    r"scripts/",
]

for f in sorted(os.listdir(ROOT)):
    text = open(os.path.join(ROOT, f), encoding="utf-8").read()
    lines = text.splitlines()
    out = []
    for i, line in enumerate(lines):
        for p in PATS:
            if re.search(p, line):
                out.append(f"  L{i+1}: {line.strip()[:170]}")
                break
    if out:
        print(f"### {f}")
        print("\n".join(out))
        print()
