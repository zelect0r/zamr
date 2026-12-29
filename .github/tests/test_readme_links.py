#!/usr/bin/env python3
"""Check all http(s) links in README.md and docs/weekly/*.md.

Only the first N links are checked to stay friendly to external sites;
failures raise an error for CI.
"""
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

LIMIT = 60
TIMEOUT = 20
UA = "Mozilla/5.0 (compatible; zamr-link-check/1.0)"
# Our own Pages deployment is already verified by the GitHub Pages build.
SKIP_HOSTS = {"zelect0r.github.io"}


def extract_links(text):
    return re.findall(r"https?://[^\s)\]>\"']+", text)


def check(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA}, method="GET")
    for attempt in range(2):
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                return resp.status < 400
        except (urllib.error.HTTPError, urllib.error.URLError, OSError, ValueError) as exc:
            code = getattr(exc, "code", None)
            if code is not None and code < 400:
                return True
            if attempt == 0:
                import time
                time.sleep(2)
    return False


def main():
    root = Path(__file__).resolve().parent.parent.parent
    files = [root / "README.md"] + sorted((root / "docs/weekly").glob("*.md"))
    urls = []
    for f in files:
        if f.exists():
            urls.extend(extract_links(f.read_text(errors="ignore")))
    # De-duplicate while preserving order.
    seen = set()
    unique = []
    for u in urls:
        u = u.rstrip(".,;:!")
        if "author/my-module" in u:
            continue
        if u not in seen:
            seen.add(u)
            unique.append(u)
    unique = [u for u in unique if urllib.parse.urlparse(u).hostname not in SKIP_HOSTS]
    unique = unique[:LIMIT]
    failed = []
    for i, u in enumerate(unique, 1):
        ok = check(u)
        print(f"[{i}/{len(unique)}] {'ok ' if ok else 'BAD'} {u[:110]}")
        if not ok:
            failed.append(u)
    if failed:
        for u in failed:
            print(f"::error::Link check failed: {u}")
        return 1
    print(f"link check ok ({len(unique)} links)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
