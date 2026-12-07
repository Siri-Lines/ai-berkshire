import os
import re

DST = r"C:\Users\Siri\.workbuddy\skills\ai-berkshire"
REF = os.path.join(DST, "references")

CHECK = ["TeamCreate", "shutdown_request", "$ARGUMENTS", "python3 ", ".claude"]
EXPECT = ["$AB_PY $AB_TOOLS/", "references/"]

print("== package layout ==")
for root, dirs, files in os.walk(DST):
    rel = os.path.relpath(root, DST)
    if rel == ".":
        print(f"  (root): {len(files)} files")
    else:
        print(f"  {rel}/: {len(files)} files")

print("\n== residual client-specific tokens outside the adapter banner ==")
problems = 0
for f in sorted(os.listdir(REF)):
    text = open(os.path.join(REF, f), encoding="utf-8").read()
    # banner is everything up to the first "---" separator line after it
    banner_end = text.find("\n\n", text.find("**报告输出目录**"))
    body = text[banner_end:] if banner_end > 0 else text
    bad = [k for k in CHECK if k in body]
    if bad:
        problems += 1
        print(f"  {f}: {bad}")
if not problems:
    print("  none")

print("\n== sample rewrites (earnings-review.md) ==")
text = open(os.path.join(REF, "earnings-review.md"), encoding="utf-8").read()
for m in re.finditer(r".*\$AB_PY.*|.*references/.*|.*用户请求.*", text):
    print("  " + m.group(0).strip()[:150])
