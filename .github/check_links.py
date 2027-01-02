#!/usr/bin/env python3
"""Verify that every published newest download URL resolves (HTTP 200/206).

Parallel bounded HEAD checks replace a serial curl loop so a large index can
be validated in seconds instead of minutes. Uses curl for redirect following
and retry semantics identical to the previous workflow step.
"""
import argparse
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path


def check_one(entry):
    module_id, url = entry
    code = "000"
    try:
        p = subprocess.run(
            [
                "curl", "-sSIL", "-o", "/dev/null", "-w", "%{http_code}",
                "--retry", "2", "--retry-delay", "3",
                "--connect-timeout", "15", "--max-time", "60",
                url,
            ],
            capture_output=True,
            text=True,
            timeout=150,
        )
        code = p.stdout.strip() or "000"
    except (OSError, subprocess.TimeoutExpired):
        code = "000"
    return module_id, url, code


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--workers", type=int, default=16)
    args = parser.parse_args()

    index = json.loads((Path(args.root) / "json/modules.json").read_text(encoding="utf-8"))
    entries = [
        (m.get("id", "?"), (m.get("versions") or [{}])[0].get("zipUrl", ""))
        for m in index.get("modules") or []
    ]
    if not entries:
        print("::error::json/modules.json contains no modules to verify")
        return 1

    failed = 0
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = [pool.submit(check_one, entry) for entry in entries]
        for future in as_completed(futures):
            module_id, url, code = future.result()
            if code in ("200", "206"):
                print(f"{module_id}: HTTP {code}")
            else:
                print(f"::error::Module {module_id}: download link not reachable (HTTP {code}): {url}")
                failed += 1
    print(f"checked {len(entries)} download links, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
