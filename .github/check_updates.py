#!/usr/bin/env python3
"""Trigger the full module update workflow when an upstream release changes.

The hourly job in update-modules.yml is the safety net, but GitHub can delay
scheduled runs for hours. This lightweight check runs four times per hour, uses
the same asset selection as update_urls.py, and only dispatches the expensive
sync/index job when a published release ZIP no longer matches the one tracked
in modules/<id>/update.json. It covers every enabled track, not just rdes.
"""

import json
import os
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parent))
from update_urls import (  # noqa: E402
    api_get,
    fetch_gitlab_versions,
    gitlab_repo_pair,
    pick_asset,
    repo_pair,
)

ROOT = Path(__file__).resolve().parent.parent
UPDATER_WORKFLOW = "update-modules.yml"


def tracked_zip_url(update_file: Path) -> str:
    try:
        with update_file.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return ""
    versions = data.get("versions") or []
    return (versions[0].get("zipUrl") if versions else "") or ""


def latest_zip_url(track: dict, module_id: str, hint: str, token: str):
    options = track.get("options") or {}
    gitlab_options = options.get("gitlab") or {}
    if gitlab_options.get("all_versions"):
        pair = gitlab_repo_pair(
            track.get("source") or track.get("homepage") or track.get("update_to") or ""
        )
        if not pair:
            return None, "no GitLab repository configured"
        variant = gitlab_options.get("variant", "default")
        versions = fetch_gitlab_versions(*pair, module_id, variant)
        if not versions:
            return None, "no GitLab releases found"
        return versions[0]["zipUrl"], None

    pair = repo_pair(track.get("update_to") or "")
    if not pair:
        return None, "not a GitHub repository"
    url = f"https://api.github.com/repos/{pair[0]}/{pair[1]}/releases?per_page=1"
    try:
        releases = api_get(url, token)
    except HTTPError as exc:
        return None, f"HTTP {exc.code} for {pair[1]}"
    except (URLError, OSError, ValueError) as exc:
        return None, f"network error for {pair[1]}: {exc}"
    if not releases:
        return None, "no GitHub releases found"

    asset = pick_asset(
        module_id,
        releases[0].get("assets") or [],
        hint,
        require_module_match=bool(
            ((track.get("options") or {}).get("github") or {}).get("multi_app")
        ),
    )
    if asset is None:
        return None, "no matching release asset"
    return asset["browser_download_url"], None


def updater_is_running(repository: str, token: str) -> bool:
    url = (
        f"https://api.github.com/repos/{repository}/actions/workflows/"
        f"{UPDATER_WORKFLOW}/runs?per_page=10"
    )
    try:
        data = api_get(url, token)
    except (HTTPError, URLError, OSError, ValueError) as exc:
        print(f"could not check updater runs: {exc}")
        return False
    return any(
        run.get("status") in ("queued", "in_progress")
        for run in data.get("workflow_runs") or []
    )


def dispatch_updater(repository: str, token: str, stale: list) -> None:
    url = (
        f"https://api.github.com/repos/{repository}/actions/workflows/"
        f"{UPDATER_WORKFLOW}/dispatches"
    )
    payload = json.dumps({"ref": "main"}).encode("utf-8")
    request = Request(
        url,
        data=payload,
        method="POST",
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "zamr-update-check",
        },
    )
    try:
        with urlopen(request, timeout=60) as response:
            response.read()
    except (HTTPError, URLError, OSError) as exc:
        raise SystemExit(f"could not dispatch updater: {exc}")
    print(f"dispatched {UPDATER_WORKFLOW} for: {', '.join(name for name, _, _ in stale)}")


def main() -> None:
    token = os.getenv("GITHUB_TOKEN") or os.getenv("GITHUB_API_TOKEN") or ""
    repository = os.getenv("GITHUB_REPOSITORY") or "zelect0r/zamr"

    stale = []
    for track_file in sorted((ROOT / "modules").glob("*/track.json")):
        track = json.load(track_file.open("r", encoding="utf-8"))
        module_id = track.get("id")
        if not module_id or track.get("enable") is False:
            continue

        update_file = track_file.parent / "update.json"
        if not update_file.is_file():
            continue
        current_url = tracked_zip_url(update_file)
        hint = current_url.rstrip("/").rsplit("/", 1)[-1]
        if hint.lower().endswith(".zip"):
            hint = hint[:-4]

        latest_url, error = latest_zip_url(track, module_id, hint, token)
        if error:
            print(f"[{module_id}] {error}")
            continue
        if not latest_url:
            continue
        if latest_url != current_url:
            stale.append((module_id, current_url, latest_url))
            print(f"[{module_id}] new release asset: {latest_url.rsplit('/', 1)[-1]}")

    if not stale:
        print("all enabled modules point at their current release asset")
        return
    if not token:
        print("no token available, refusing to dispatch")
        return
    if updater_is_running(repository, token):
        print("updater already queued or running, skipping dispatch")
        return
    dispatch_updater(repository, token, stale)


if __name__ == "__main__":
    main()
