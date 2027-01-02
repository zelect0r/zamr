#!/usr/bin/env python3
"""Validate canonical top-level json/modules.json schema and core invariants.

mmrl-util sync emits a nested ``metadata`` / bloated ``track`` shape with an
empty top-level license for any module whose update.json it refreshes.
.github/update_urls.py normalizes those entries back to the canonical shape;
this test fails the build if a regression ever reaches main.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_licenses import ALLOWED  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent.parent
REQUIRED = (
    "id", "name", "version", "versionCode", "author", "description",
    "category", "categories", "homepage", "license", "verified", "size",
    "track", "versions",
)
INT32_MIN, INT32_MAX = -(1 << 31), (1 << 31) - 1


def main():
    errors = []
    index = json.loads((ROOT / "json/modules.json").read_text(encoding="utf-8"))
    modules = index.get("modules") or []
    ids = set()

    for m in modules:
        mid = m.get("id", "?")
        label = f"json/modules.json [{mid}]"
        if mid in ids:
            errors.append(f"{label}: duplicate module id")
        ids.add(mid)
        for key in REQUIRED:
            if key not in m:
                errors.append(f"{label}: missing top-level field {key!r}")
        if "metadata" in m:
            errors.append(f"{label}: nested metadata must be normalized away")
        track = m.get("track")
        if isinstance(track, dict) and ("options" in track or "enable" in track):
            errors.append(f"{label}: bloated mmrl-util track object not normalized")
        lic = (m.get("license") or "").strip()
        if lic not in ALLOWED:
            errors.append(f"{label}: license {lic!r} not in allowlist")
        if not (m.get("category") or "").strip():
            errors.append(f"{label}: missing top-level category")
        if not isinstance(m.get("categories"), list) or not m["categories"]:
            errors.append(f"{label}: missing top-level categories")
        for code in [m.get("versionCode", 0)] + [
            v.get("versionCode", 0) for v in (m.get("versions") or [])
        ]:
            try:
                value = int(code)
            except (TypeError, ValueError):
                errors.append(f"{label}: invalid versionCode {code!r}")
                continue
            if value < INT32_MIN or value > INT32_MAX:
                errors.append(f"{label}: versionCode {value} outside int32 range")
        versions = m.get("versions") or []
        if not versions:
            errors.append(f"{label}: no versions")
        else:
            url = (versions[0].get("zipUrl") or "").strip()
            if not url or "github.io" in url.lower():
                errors.append(f"{label}: invalid or self-hosted versions[0].zipUrl {url!r}")
            stamps = [v.get("timestamp") or 0 for v in versions]
            if stamps != sorted(stamps, reverse=True):
                errors.append(f"{label}: versions not sorted newest-first")

    expected = {
        json.loads(p.read_text(encoding="utf-8")).get("id")
        for p in (ROOT / "modules").glob("*/track.json")
        if json.loads(p.read_text(encoding="utf-8")).get("enable") is not False
    }
    if expected != ids:
        errors.append(
            f"enabled tracks and index disagree: "
            f"missing={sorted(expected - ids)}, extra={sorted(ids - expected)}"
        )

    if errors:
        for err in errors:
            print(f"::error::{err}")
        return 1
    print(f"index schema check ok ({len(modules)} modules)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
