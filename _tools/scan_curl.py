import os
import re

SCRIPTS = r"C:\Users\Siri\.workbuddy\skills\ai-berkshire\scripts"
for f in sorted(os.listdir(SCRIPTS)):
    text = open(os.path.join(SCRIPTS, f), encoding="utf-8", errors="replace").read()
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if "/usr/bin/" in line or "/bin/sh" in line or "subprocess.run" in line or 'shell=True' in line:
            print(f"{f}:L{i+1}: {line.strip()[:120]}")
