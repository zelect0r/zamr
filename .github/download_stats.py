#!/usr/bin/env python3
"""Collect GitHub release download counts for the latest release of each module.

Writes json/downloads.json as {"updated": <unix ts>, "downloads": {<module_id>: <count>}}.
Only modules whose latest release points at a GitHub release are included;
modules hosted elsewhere (e.g. GitLab) or without a resolvable release are
skipped (they simply do not appear in the map).

Uses the GitHub REST API via the gh CLI (GITHUB_TOKEN in CI) with a fallback
to direct HTTP requests when gh is unavailable. The count is the sum of the
download_count of all assets of that release (matching what GitHub's UI shows
for the release page).
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API = "https://api.github.com"


def gh_api(path, token):
    """Return parsed JSON from the GitHub REST API (gh CLI preferred)."""
    if shutil_which("gh"):
        p = subprocess.run(
            ["gh", "api", "--jq", ".", path],
            capture_output=True,
            text=True,
            env={**os.environ, "GITHUB_TOKEN": token or ""},
        )
        if p.returncode == 0:
            return json.loads(p.stdout or "null")
        # gh exits 1 for 404; try to get the status
        err = p.stderr.strip()
        if "404" in err:
            return None
        raise RuntimeError(f"gh api failed for {path}: {err}")
    # Fallback: direct HTTP
    req = urllib.request.Request(f"{API}/{path}", headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "zamr-download-stats",
    })
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        if e.code in (403, 429):
            time.sleep(60)
            raise
        raise


def shutil_which(name):
    import shutil
    return shutil.which(name)


def extract_repo(url):
    """Return 'owner/repo' if url is a GitHub repo URL, else None."""
    m = re.match(r"https?://github\.com/([^/]+/[^/?#]+)", url or "")
    if not m:
        return None
    repo = m.group(1).rstrip("/")
    if repo.endswith(".git"):
        repo = repo[:-4]
    return repo


def release_tag_from_zip(zipurl):
    """Extract the release tag from a /releases/download/<tag>/... URL."""
    m = re.search(r"/releases/download/([^/]+)/", zipurl or "")
    return m.group(1) if m else None


def release_downloads(repo, tag, token):
    """Sum of asset download_count for a release; None if not found."""
    if tag:
        data = gh_api(f"repos/{repo}/releases/tags/{tag}", token)
    else:
        data = gh_api(f"repos/{repo}/releases/latest", token)
    if data is None:
        return None
    assets = data.get("assets") or []
    return sum(int(a.get("download_count") or 0) for a in assets)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    root = Path(args.root)

    token = os.environ.get("GITHUB_TOKEN", "").strip()
    index = json.loads((root / "json/modules.json").read_text())

    results = {}
    errors = []
    for mod in index.get("modules", []):
        mid = mod.get("id")
        if not mid:
            continue
        track = root / f"modules/{mid}/track.json"
        source = None
        if track.is_file():
            try:
                source = json.loads(track.read_text()).get("update_to")
            except Exception:
                source = None
        if not source:
            source = mod.get("homepage") or (mod.get("track") or {}).get("source")
        repo = extract_repo(source)
        if not repo:
            continue  # GitLab or other non-GitHub host
        versions = mod.get("versions") or []
        if not versions:
            continue
        tag = release_tag_from_zip(versions[0].get("zipUrl") or "")
        try:
            count = release_downloads(repo, tag, token)
        except Exception as e:
            errors.append(f"{mid}: {e}")
            continue
        if count is None:
            # No release found at that tag/latest -> try latest as fallback
            try:
                count = release_downloads(repo, None, token)
            except Exception as e:
                errors.append(f"{mid}: {e}")
                continue
        if count is not None:
            results[mid] = count
        time.sleep(0.4)

    out = {"updated": int(time.time()), "downloads": results}
    out["total_downloads"] = sum(results.values())
    # Keep a daily history of the cumulative total for charts.
    history = {}
    dl_path = root / "json/downloads.json"
    if dl_path.exists():
        try:
            history = json.loads(dl_path.read_text()).get('history') or {}
        except Exception:
            history = {}
    history[datetime.now(timezone.utc).date().isoformat()] = out["total_downloads"]
    out["history"] = history
    dl_path.write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n"
    )
    print(f"wrote json/downloads.json with {len(results)} modules, total_downloads={out['total_downloads']}")
    for e in errors:
        print(f"  warn: {e}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
