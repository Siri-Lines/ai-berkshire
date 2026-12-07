"""Make the ported calculator scripts Windows-friendly.

Upstream calls `/usr/bin/curl` (macOS/Linux path) in ashare_data.py, and bare `curl`
elsewhere. On Windows curl.exe lives in System32 and is on PATH, so we only need to
fix the hard-coded absolute path and add a urllib fallback for machines without curl.
"""

import os

SCRIPTS = r"C:\Users\Siri\.workbuddy\skills\ai-berkshire\scripts"

OLD = '''def _curl(url):
    """用 curl --noproxy 直连，绕过系统代理。"""
    result = subprocess.run(
        ["/usr/bin/curl", "-s", "--noproxy", "*",
         "-H", "User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
         url],
        capture_output=True, timeout=_TIMEOUT,
    )
    if result.returncode != 0 or not result.stdout.strip():
        raise ConnectionError(f"请求失败: {url}")
    # 腾讯行情 API 返回 GBK 编码，其他返回 UTF-8
    try:
        return result.stdout.decode("utf-8")
    except UnicodeDecodeError:
        return result.stdout.decode("gbk")
'''

NEW = '''def _curl(url, timeout=None):
    """取回 URL 文本。优先用系统 curl（--noproxy 绕过代理），不可用时回落到 urllib。

    Windows 适配：上游硬编码 /usr/bin/curl，此处改为 shutil.which 动态定位。
    """
    import shutil as _shutil
    import urllib.request as _urlrequest

    timeout = timeout or _TIMEOUT
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    curl_bin = _shutil.which("curl")
    if curl_bin:
        result = subprocess.run(
            [curl_bin, "-s", "--noproxy", "*",
             "-H", f"User-Agent: {headers['User-Agent']}",
             url],
            capture_output=True, timeout=timeout,
        )
        if result.returncode == 0 and result.stdout.strip():
            for enc in ("utf-8", "gbk"):
                try:
                    return result.stdout.decode(enc)
                except UnicodeDecodeError:
                    continue
            return result.stdout.decode("utf-8", errors="replace")
    try:
        req = _urlrequest.Request(url, headers=headers)
        with _urlrequest.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
    except Exception as exc:  # noqa: BLE001
        raise ConnectionError(f"请求失败: {url} ({exc})") from exc
    # 腾讯行情 API 返回 GBK 编码，其他返回 UTF-8
    for enc in ("utf-8", "gbk"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")
'''

path = os.path.join(SCRIPTS, "ashare_data.py")
text = open(path, encoding="utf-8").read()
if OLD in text:
    open(path, "w", encoding="utf-8").write(text.replace(OLD, NEW))
    print("patched ashare_data.py _curl")
elif "/usr/bin/curl" in text:
    print("!! ashare_data.py still has /usr/bin/curl but the block did not match")
else:
    print("ashare_data.py already patched")

# report any remaining hard-coded unix binary paths across the package
left = []
for f in sorted(os.listdir(SCRIPTS)):
    body = open(os.path.join(SCRIPTS, f), encoding="utf-8", errors="replace").read()
    if "/usr/bin/" in body.replace("#!/usr/bin/env python3", ""):
        left.append(f)
print("remaining unix absolute paths:", left or "none")
