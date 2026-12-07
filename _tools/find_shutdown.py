import os

REF = r"C:\Users\Siri\.workbuddy\skills\ai-berkshire\references"
for f in ["investment-team.md", "news-pulse.md"]:
    lines = open(os.path.join(REF, f), encoding="utf-8").read().splitlines()
    for i, line in enumerate(lines):
        if "shutdown_request" in line:
            print(f"### {f}")
            for j in range(max(0, i - 3), min(len(lines), i + 3)):
                print(f"  L{j+1}: {lines[j]}")
            print()
