#!/usr/bin/env python3
"""Temporarily disable unchanged tracks before running `mmrl-util sync`.

mmrl-util downloads and parses every enabled module's latest release ZIP on
each sync, even when no upstream release changed. This script compares the
currently tracked release asset against the upstream release asset (using the
same selection logic as check_updates.py / update_urls.py) and flips `enable`
to false only for tracks whose asset is unchanged. After sync, run with
`--restore` to put the original track.json files back byte-for-byte.

Only tracks with a definitive asset match are skipped; API errors leave the
track enabled so mmrl-util still gets a chance to refresh it.
"""
import argparse
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_updates import latest_zip_url, tracked_zip_url  # noqa: E402


def _check_one(item, token):
    track_file, track, module_id, current_url = item
    hint = current_url.rstrip("/").rsplit("/", 1)[-1]
    if hint.lower().endswith(".zip"):
        hint = hint[:-4]
    latest_url, error = latest_zip_url(track, module_id, hint, token)
    return item, latest_url, error


def prepare(root: Path, state: Path, token: str, workers: int) -> int:
    items = []
    for track_file in sorted((root / "modules").glob("*/track.json")):
        try:
            track = json.loads(track_file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not track.get("id") or track.get("enable") is False:
            continue
        update_file = track_file.parent / "update.json"
        if not update_file.is_file():
            continue
        current_url = tracked_zip_url(update_file)
        if not current_url:
            continue
        items.append((track_file, track, track["id"], current_url))

    if not token:
        print("prepare_sync: no GITHUB_TOKEN; keeping all tracks enabled")
        state.write_text(json.dumps({"disabled": {}}), encoding="utf-8")
        return 0

    disabled = {}
    skipped = 0
    errors = 0
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        futures = [pool.submit(_check_one, item, token) for item in items]
        for future in as_completed(futures):
            item, latest_url, error = future.result()
            track_file, track, module_id, current_url = item
            if error:
                errors += 1
                print(f"prepare_sync: [{module_id}] check failed ({error}); keeping enabled")
                continue
            if latest_url != current_url:
                continue
            original = track_file.read_text(encoding="utf-8")
            disabled[track_file.relative_to(root).as_posix()] = original
            track["enable"] = False
            track_file.write_text(
                json.dumps(track, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            skipped += 1

    state.write_text(
        json.dumps({"disabled": disabled}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        f"prepare_sync: {len(items)} enabled tracks, "
        f"skipped {skipped} unchanged, {len(items) - skipped} to sync, {errors} check errors"
    )
    return 0


def restore(root: Path, state: Path) -> int:
    if not state.is_file():
        print("prepare_sync: no state file to restore")
        return 0
    data = json.loads(state.read_text(encoding="utf-8"))
    disabled = data.get("disabled") or {}
    for rel_path, original in disabled.items():
        (root / rel_path).write_text(original, encoding="utf-8")
    print(f"prepare_sync: restored {len(disabled)} track.json files")
    state.unlink(missing_ok=True)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--state", default="/tmp/zamr-sync-disabled.json")
    parser.add_argument("--workers", type=int, default=10)
    parser.add_argument("--restore", action="store_true")
    args = parser.parse_args()
    root = Path(args.root)
    state = Path(args.state)
    if args.restore:
        return restore(root, state)
    return prepare(root, state, os.getenv("GITHUB_TOKEN", "").strip(), args.workers)


if __name__ == "__main__":
    sys.exit(main())
