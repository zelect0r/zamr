#!/usr/bin/env python3
"""Detect archived or missing upstream GitHub repositories used by enabled tracks.

Reports findings as an informational issue ([archived-upstream]) so stale
sources like archived addon repos can be removed deliberately, without
silently dropping modules from the index.
"""
import argparse
import json
import os
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parent))
from update_urls import api_get, repo_pair  # noqa: E402

MARKER = "[archived-upstream]"


def collect_repos(root: Path):
    repos = defaultdict(list)
    for track_file in sorted((root / "modules").glob("*/track.json")):
        try:
            track = json.loads(track_file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if track.get("enable") is False:
            continue
        module_id = track.get("id")
        if not module_id:
            continue
        pair = (
            repo_pair(track.get("update_to") or "")
            or repo_pair(track.get("source") or "")
            or repo_pair(track.get("homepage") or "")
        )
        if pair:
            repos[f"{pair[0]}/{pair[1]}"].append(module_id)
    return repos


def check_repo(key, token):
    try:
        data = api_get(f"https://api.github.com/repos/{key}", token)
    except HTTPError as exc:
        if exc.code == 404:
            return key, "missing", "HTTP 404 (repository not found)"
        return key, "error", f"HTTP {exc.code}"
    except Exception as exc:
        return key, "error", str(exc)
    if data.get("archived"):
        return key, "archived", "upstream repository is archived"
    if data.get("disabled"):
        return key, "disabled", "upstream repository is disabled"
    return key, "ok", ""


def sync_issue(repository, token, findings):
    lp = subprocess.run(
        ["gh", "api", f"repos/{repository}/issues?state=open&per_page=100",
         "--jq", f'.[] | select(.title | startswith("{MARKER}")) | .number'],
        capture_output=True, text=True,
        env={**os.environ, "GH_TOKEN": token},
    )
    existing = [int(x) for x in lp.stdout.split() if x.strip().isdigit()]

    if findings:
        body = "\n".join(
            f"- `{key}` ({status}): {detail} — modules: {', '.join(sorted(ids))}"
            for key, status, detail, ids in findings
        ) + "\n"
        title = f"{MARKER} Archived or missing upstream repositories"
        if existing:
            subprocess.run(
                ["gh", "issue", "edit", "-R", repository, str(existing[0]), "--body", body],
                check=True, env={**os.environ, "GH_TOKEN": token},
            )
        else:
            subprocess.run(
                ["gh", "issue", "create", "-R", repository, "--title", title, "--body", body],
                check=True, env={**os.environ, "GH_TOKEN": token},
            )
    else:
        for n in existing:
            subprocess.run(
                ["gh", "issue", "close", "-R", repository, str(n),
                 "--comment", "All enabled upstream GitHub repositories are active."],
                check=True, env={**os.environ, "GH_TOKEN": token},
            )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--issue", action="store_true")
    args = parser.parse_args()

    token = os.getenv("GITHUB_TOKEN", "").strip()
    repos = collect_repos(Path(args.root))
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        results = list(pool.map(lambda key: check_repo(key, token), sorted(repos)))

    findings = []
    for key, status, detail in results:
        if status == "ok":
            continue
        ids = repos[key]
        findings.append((key, status, detail, ids))
        print(f"[{status}] {key}: {detail} (modules: {', '.join(sorted(ids))})")

    print(f"checked {len(repos)} upstream GitHub repos, {len(findings)} problems")
    if args.issue and token:
        sync_issue(os.getenv("GITHUB_REPOSITORY", "zelect0r/zamr"), token, findings)
    return 0


if __name__ == "__main__":
    sys.exit(main())
