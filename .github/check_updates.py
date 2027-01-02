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
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parent))
from update_urls import (  # noqa: E402
    VERSION_IN_NAME_RE,
    api_get,
    fetch_gitlab_versions,
    gitlab_repo_pair,
    pick_asset,
    repo_pair,
    version_token_from_name,
)

ROOT = Path(__file__).resolve().parent.parent
UPDATER_WORKFLOW = "update-modules.yml"
WATCHDOG_PREFIX = "[watchdog]"


def watchdog_enabled() -> bool:
    """Feature toggle backed by the WATCHDOG_ENABLED repo variable.

    Defaults to enabled. Set the repository variable to "false", "0",
    "off" or "no" (on GitHub: Settings -> Secrets and variables -> Actions
    -> Variables) to disable the watchdog without touching the code.
    """
    value = os.getenv("WATCHDOG_ENABLED", "").strip().lower()
    return value not in ("0", "false", "off", "no")


def _version_tuple(value: str):
    """Dotted version string -> comparable tuple of ints, or None."""
    match = VERSION_IN_NAME_RE.search(value)
    if not match:
        return None
    try:
        return tuple(int(part) for part in match.group(1).lstrip("v").split("."))
    except ValueError:
        return None


def watchdog_findings(token: str) -> list:
    """Report multi-app tracks that have a newer matching upstream asset but
    were not offered an update (e.g. the newest release contains only a
    sibling app, or asset matching silently stopped working)."""
    def check_one(track_file):
        try:
            track = json.load(track_file.open("r", encoding="utf-8"))
        except (OSError, ValueError):
            return None
        module_id = track.get("id")
        options = track.get("options") or {}
        github_options = options.get("github") or {}
        if not module_id or not github_options.get("multi_app"):
            return None
        pair = repo_pair(track.get("update_to") or "")
        if not pair:
            return None
        url = (
            f"https://api.github.com/repos/{pair[0]}/{pair[1]}/releases"
            "?per_page=10"
        )
        try:
            releases = api_get(url, token)
        except (HTTPError, URLError, OSError, ValueError) as exc:
            print(f"[{module_id}] watchdog: cannot fetch releases: {exc}")
            return None
        update_file = track_file.parent / "update.json"
        if not update_file.is_file():
            return None
        try:
            current = (
                json.load(update_file.open("r", encoding="utf-8")).get("versions") or [{}]
            )[0]
        except (OSError, ValueError):
            return None
        tracked_version = (current.get("version") or "").strip()
        if not tracked_version:
            return None
        matched = None
        for release in releases:
            asset = pick_asset(
                module_id, release.get("assets") or [], require_module_match=True
            )
            if asset is not None:
                matched = (release, asset)
                break
        if matched is None:
            return None
        release, asset = matched
        available = (version_token_from_name(asset.get("name") or "") or "").strip()
        if not available:
            return None
        tracked_tuple = _version_tuple(tracked_version)
        available_tuple = _version_tuple(available)
        if tracked_tuple is None or available_tuple is None:
            return None
        if available_tuple > tracked_tuple:
            return {
                "module_id": module_id,
                "tracked": tracked_version,
                "available": available,
                "tag": release.get("tag_name") or release.get("name") or "",
                "url": asset.get("browser_download_url") or "",
            }
        return None

    files = sorted((ROOT / "modules").glob("*/track.json"))
    with ThreadPoolExecutor(max_workers=8) as pool:
        return [f for f in pool.map(check_one, files) if f]


def _gh_request(method: str, url: str, payload: dict, token: str):
    request = Request(
        url,
        data=json.dumps(payload).encode("utf-8") if payload is not None else None,
        method=method,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "zamr-watchdog",
        },
    )
    # Back off on rate limits (403/429); the API reports a retry-after
    # time. Retry a few times before giving up on the request.
    last_error = None
    for attempt in range(3):
        try:
            with urlopen(request, timeout=60) as response:
                return json.load(response)
        except HTTPError as e:
            if e.code in (403, 429) and attempt < 2:
                retry_after = e.headers.get("Retry-After")
                try:
                    delay = float(retry_after) if retry_after else 60.0
                except (TypeError, ValueError):
                    delay = 60.0
                time.sleep(delay)
                last_error = e
                continue
            raise
    raise last_error


def _open_watchdog_issues(repository: str, token: str) -> list:
    url = f"https://api.github.com/repos/{repository}/issues?state=open&per_page=100"
    try:
        issues = api_get(url, token)
    except (HTTPError, URLError, OSError, ValueError) as exc:
        print(f"could not list watchdog issues: {exc}")
        return []
    return [
        issue
        for issue in issues
        if (issue.get("title") or "").startswith(WATCHDOG_PREFIX)
        and not issue.get("pull_request")
    ]


def sync_watchdog_issues(repository: str, token: str, findings: list) -> None:
    """Open an issue per stale module and close ones that are resolved."""
    if not token:
        return
    if updater_is_running(repository, token):
        print("updater queued or running; skipping watchdog issue updates")
        return
    issues = _open_watchdog_issues(repository, token)
    stale_modules = {finding["module_id"] for finding in findings}
    for finding in findings:
        if any(finding["module_id"] in (issue.get("title") or "") for issue in issues):
            continue
        title = (
            f"{WATCHDOG_PREFIX} {finding['module_id']}: {finding['available']} "
            f"upstream, {finding['tracked']} tracked"
        )
        body = (
            "A newer version is available upstream but was not offered as an "
            "update by the automatic module checker.\n\n"
            f"- Module: `{finding['module_id']}`\n"
            f"- Tracked version: `{finding['tracked']}`\n"
            f"- Available version: `{finding['available']}` "
            f"(release tag `{finding['tag']}`)\n"
            f"- Asset: {finding['url']}\n\n"
            "This issue is created and closed automatically by the watchdog; "
            "it disappears once the tracked version catches up."
        )
        try:
            _gh_request(
                "POST",
                f"https://api.github.com/repos/{repository}/issues",
                {"title": title, "body": body, "labels": ["watchdog"]},
                token,
            )
            print(
                f"[watchdog] opened issue for {finding['module_id']}: "
                f"{finding['available']}"
            )
        except (HTTPError, URLError, OSError) as exc:
            print(f"could not open watchdog issue: {exc}")
    for issue in issues:
        title = issue.get("title") or ""
        if any(module_id in title for module_id in stale_modules):
            continue
        try:
            _gh_request(
                "PATCH",
                f"https://api.github.com/repos/{repository}/issues/{issue['number']}",
                {"state": "closed"},
                token,
            )
            print(f"[watchdog] closed issue #{issue['number']} ({title[:40]}…)")
        except (HTTPError, URLError, OSError) as exc:
            print(f"could not close watchdog issue: {exc}")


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

    def check_track(track_file):
        try:
            track = json.load(track_file.open("r", encoding="utf-8"))
        except (OSError, ValueError):
            return None
        module_id = track.get("id")
        if not module_id or track.get("enable") is False:
            return None

        update_file = track_file.parent / "update.json"
        if not update_file.is_file():
            return None
        current_url = tracked_zip_url(update_file)
        if not current_url:
            return None
        hint = current_url.rstrip("/").rsplit("/", 1)[-1]
        if hint.lower().endswith(".zip"):
            hint = hint[:-4]

        latest_url, error = latest_zip_url(track, module_id, hint, token)
        if error:
            print(f"[{module_id}] {error}")
            return None
        if not latest_url:
            return None
        if latest_url != current_url:
            print(f"[{module_id}] new release asset: {latest_url.rsplit('/', 1)[-1]}")
            return (module_id, current_url, latest_url)
        return None

    files = sorted((ROOT / "modules").glob("*/track.json"))
    with ThreadPoolExecutor(max_workers=10) as pool:
        stale = [entry for entry in pool.map(check_track, files) if entry]

    if watchdog_enabled():
        findings = watchdog_findings(token)
        for finding in findings:
            print(
                f"[{finding['module_id']}] watchdog: {finding['available']} "
                f"upstream (tag {finding['tag']}), tracked "
                f"{finding['tracked']} — not offered"
            )
        if findings and token and repository:
            sync_watchdog_issues(repository, token, findings)
    else:
        print("watchdog disabled (WATCHDOG_ENABLED)")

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
