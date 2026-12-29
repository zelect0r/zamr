#!/usr/bin/env python3
"""Validate module license fields against a known allowlist.

Licenses must be a valid SPDX identifier or one of the special values
"Unknown" or "Proprietary". Checks every modules/*/track.json and the
published json/modules.json entries.
"""
import json
import sys
from pathlib import Path

ALLOWED = {
    "Apache-2.0", "GPL-2.0", "GPL-3.0", "AGPL-3.0", "LGPL-2.1",
    "LGPL-3.0", "MIT", "MPL-2.0", "BSD-2-Clause", "BSD-3-Clause",
    "ISC", "Unlicense", "CC0-1.0", "WTFPL", "Zlib",
    "Unknown", "Proprietary",
}


def main():
    root = Path(__file__).resolve().parent.parent.parent
    errors = []

    for track in sorted((root / "modules").glob("*/track.json")):
        try:
            data = json.loads(track.read_text())
        except Exception as exc:
            errors.append(f"{track}: invalid JSON: {exc}")
            continue
        lic = (data.get("license") or "").strip()
        if lic not in ALLOWED:
            errors.append(f"{track}: license {lic!r} not in allowlist")

    index = root / "json/modules.json"
    if index.exists():
        data = json.loads(index.read_text())
        for m in data.get("modules", []):
            lic = (m.get("license") or "").strip()
            if lic not in ALLOWED:
                errors.append(f"json/modules.json [{m.get('id')}]: license {lic!r} not in allowlist")

    if errors:
        for e in errors:
            print(f"::error::{e}")
        return 1
    print("license check ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
