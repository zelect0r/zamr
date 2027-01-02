#!/usr/bin/env python3
"""Offline smoke tests for pure helpers in .github/update_urls.py.

Run via `python3 .github/tests/test_update_urls_smoke.py`. Exits non-zero on
failure so it can be wired into CI.
"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SPEC = importlib.util.spec_from_file_location(
    "update_urls", ROOT / ".github/update_urls.py"
)
u = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(u)

FAILURES = []


def check(name, got, expected):
    if got != expected:
        FAILURES.append(f"{name}: expected {expected!r}, got {got!r}")
        print(f"FAIL {name}: expected {expected!r}, got {got!r}")
    else:
        print(f"ok   {name}")


# version_code_from_tag
check("vcode v1.0.5", u.version_code_from_tag("v1.0.5"), 105)
check("vcode plain number", u.version_code_from_tag("20221141"), 20221141)
check("vcode empty", u.version_code_from_tag(""), 0)
check("vcode None", u.version_code_from_tag(None), 0)

# sanitize_version_code
check("sanitize None", u.sanitize_version_code(None), None)
check("sanitize clamp high", u.sanitize_version_code(1 << 40), u.INT32_MAX)
check("sanitize clamp low", u.sanitize_version_code(-(1 << 40)), u.INT32_MIN)
check("sanitize garbage", u.sanitize_version_code("abc"), None)
check("sanitize keep", u.sanitize_version_code(12345), 12345)

# parse_timestamp
import datetime
ts = u.parse_timestamp("2026-12-28T00:00:00Z")
expected_ts = int(datetime.datetime(2026, 12, 28, tzinfo=datetime.timezone.utc).timestamp())
check("parse_timestamp iso", ts, expected_ts)
check("parse_timestamp empty int", isinstance(u.parse_timestamp(""), int), True)

# patch_versions (newest-first by versionCode)
versions = [
    {"version": "v1.0.0", "versionCode": 100},
    {"version": "v2.0.0", "versionCode": 200},
    {"version": "v1.5.0", "versionCode": 150},
]
newest = u.patch_versions(versions)
check("patch_versions newest", newest["version"], "v2.0.0")
check("patch_versions order", [v["version"] for v in versions], ["v2.0.0", "v1.5.0", "v1.0.0"])
check("patch_versions empty", u.patch_versions([]), None)

# normalize_index_entries (mmrl-util ONLINE_JSON rebuild recovery)
sample = {
    "modules": [{
        "id": "vdgoogle",
        "metadata": {"license": "Unknown", "homepage": "https://github.com/VD171/VD-Google"},
        "track": {"type": "ONLINE_JSON", "enable": True, "options": {"github": {"source": "releases"}},
                  "source": "https://github.com/VD171/VD-Google", "added": 1798880579},
    }]
}
changed = u.normalize_index_entries(sample, Path(__file__).resolve().parent.parent.parent / "modules")
entry = sample["modules"][0]
check("normalize changed", changed, True)
check("normalize license", entry.get("license"), "AGPL-3.0")
check("normalize top-level category", entry.get("category"), "Utilities")
check("normalize compat tags", "KernelSU" in entry.get("categories", []), True)
check("normalize webui feature", entry.get("features", {}).get("webroot"), True)
check("normalize canonical track", "build_metadata" in entry.get("track", {}) and "options" not in entry.get("track", {}), True)
check("normalize no nested metadata", "metadata" in entry, False)

if FAILURES:
    print(f"\n{len(FAILURES)} failure(s)")
    sys.exit(1)
print("\nall smoke tests passed")
