"""Download xbtlin/ai-berkshire (main) as a tarball and extract to ./upstream.

No git on this machine, so we use codeload + tarfile directly.
"""
import io
import os
import sys
import tarfile
import urllib.request

URL = "https://codeload.github.com/xbtlin/ai-berkshire/tar.gz/refs/heads/main"
DEST = r"D:\Project\ai-berkshire\upstream"


def main() -> int:
    print("downloading", URL)
    req = urllib.request.Request(URL, headers={"User-Agent": "curl/8"})
    with urllib.request.urlopen(req, timeout=300) as resp:
        raw = resp.read()
    print("bytes:", len(raw))

    os.makedirs(DEST, exist_ok=True)
    n = 0
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as tf:
        for member in tf.getmembers():
            # strip the leading "ai-berkshire-main/" component
            parts = member.name.split("/", 1)
            if len(parts) < 2:
                continue
            member.name = parts[1]
            tf.extract(member, DEST, filter="data")
            n += 1
    print("extracted", n, "entries ->", DEST)
    return 0


if __name__ == "__main__":
    sys.exit(main())
