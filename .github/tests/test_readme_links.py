#!/usr/bin/env python3
"""Check all http(s) links in README.md and docs/weekly/*.md.

Only the first N links are checked to stay friendly to external sites;
failures raise an error for CI.
"""
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

LIMIT = 60
TIMEOUT = 20
WORKERS = 8
UA = "Mozilla/5.0 (compatible; zamr-link-check/1.0)"
# Our own Pages deployment is already verified by the GitHub Pages build.
SKIP_HOSTS = {"zelect0r.github.io"}


def extract_links(text):
    return re.findall(r"https?://[^\s)\]>\"']+", text)


def check(url):
    """Return (ok, transient). Transient failures warn instead of failing CI."""
    req = urllib.request.Request(url, headers={"User-Agent": UA}, method="GET")
    last = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                return resp.status < 400, False
        except (urllib.error.HTTPError, urllib.error.URLError, OSError, ValueError) as exc:
            last = exc
            code = getattr(exc, "code", None)
            if code is not None and code < 400:
                return True, False
            if attempt < 2:
                import time
                time.sleep(2 * (attempt + 1))
    transient = getattr(last, "code", None) in (429, 500, 502, 503, 504) or not isinstance(last, urllib.error.HTTPError)
    return False, transient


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
    warnings = []
    results = {}
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures = {pool.submit(check, u): (i, u) for i, u in enumerate(unique, 1)}
        for fut in as_completed(futures):
            i, u = futures[fut]
            results[i] = (u, *fut.result())
    for i in sorted(results):
        u, ok, transient = results[i]
        print(f"[{i}/{len(unique)}] {'ok ' if ok else 'warn' if transient else 'BAD'} {u[:110]}")
        if not ok:
            (warnings if transient else failed).append(u)
    for u in warnings:
        print(f"::warning::Transient link check failure (rate limit / upstream unavailable): {u}")
    if failed:
        for u in failed:
            print(f"::error::Link check failed: {u}")
        return 1
    print(f"link check ok ({len(unique)} links)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
