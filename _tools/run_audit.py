"""Run report_audit.py verdict with an inline JSON payload.

The Windows bash shim here has no coreutils (no cat), so we shell out from Python
and pass the JSON as a single argv element.
"""

import json
import os
import subprocess
import sys

PY = r"C:\Users\Siri\.workbuddy\binaries\python\versions\3.13.12\python.exe"
TOOLS = r"C:\Users\Siri\.workbuddy\skills\ai-berkshire\scripts"
REPORT_DIR = r"D:\Project\ai-berkshire\reports\光智科技"
REPORT_NAME = "光智科技-投资研究报告-20260920.md"

results_path = os.path.join(REPORT_DIR, "audit-results.json")
payload = json.load(open(results_path, encoding="utf-8"))
print(f"loaded {len(payload)} audit points")

proc = subprocess.run(
    [PY, os.path.join(TOOLS, "report_audit.py"), "verdict",
     "--results", json.dumps(payload, ensure_ascii=False),
     "--report", REPORT_NAME],
    capture_output=True,
    text=True,
    encoding="utf-8",
    errors="replace",
)
print(proc.stdout)
if proc.stderr.strip():
    print("STDERR:", proc.stderr)
sys.exit(proc.returncode)
