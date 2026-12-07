import os
import re

TOOLS = r"D:\Project\ai-berkshire\upstream\tools"
for f in sorted(os.listdir(TOOLS)):
    p = os.path.join(TOOLS, f)
    if not os.path.isfile(p):
        continue
    size = os.path.getsize(p)
    if not f.endswith(".py"):
        print(f"{f:28s} {size:8d} (non-py)")
        continue
    text = open(p, encoding="utf-8", errors="replace").read()
    imports = sorted(set(re.findall(r"^\s*(?:from|import)\s+([A-Za-z_][\w\.]*)", text, re.M)))
    third = [m for m in imports if m.split(".")[0] not in {
        "os", "sys", "re", "json", "csv", "math", "decimal", "argparse", "datetime",
        "pathlib", "typing", "collections", "itertools", "statistics", "textwrap",
        "subprocess", "urllib", "http", "io", "time", "random", "dataclasses",
        "enum", "functools", "hashlib", "base64", "logging", "abc", "copy",
    }]
    print(f"{f:28s} {size:8d}  3rd-party: {third}")
