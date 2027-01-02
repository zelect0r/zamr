#!/usr/bin/env python3
"""Refresh the marked Statistics table in README.md from json/*.json.

Idempotent: only rewrites README.md when a number actually changes.
"""
import argparse
import json
import re
import sys
from pathlib import Path

START = "<!-- STATS:START -->"
END = "<!-- STATS:END -->"
BLOCK_RE = re.compile(
    re.escape(START) + r".*?" + re.escape(END),
    re.S,
)


def _load_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def build_table(root: Path) -> str:
    modules = _load_json(root / "json/modules.json").get("modules") or []
    downloads_data = _load_json(root / "json/downloads.json")
    views_data = _load_json(root / "json/repo_views.json")
    vt_results = _load_json(root / "json/vt.json").get("results") or {}

    mod_count = len(modules)
    dl_map = downloads_data.get("downloads") or {}
    mod_with_dl = sum(1 for v in dl_map.values() if v)
    total_dl = int(downloads_data.get("total_downloads") or 0)
    total_views = int(views_data.get("total_views") or views_data.get("count") or 0)

    clean = sum(1 for r in vt_results.values() if isinstance(r, dict) and r.get("status") == "clean")
    flagged = sum(1 for r in vt_results.values() if isinstance(r, dict) and r.get("status") == "flagged")
    pending = sum(1 for r in vt_results.values() if isinstance(r, dict) and r.get("status") == "pending")

    rows = [
        START,
        "| Metric | Value |",
        "| --- | --- |",
        f"| Modules published | {mod_count:,} |",
        f"| Modules with tracked downloads | {mod_with_dl:,} |",
        f"| Total downloads (latest releases) | {total_dl:,} |",
        f"| Total views (cumulative since 28 Dec 2026) | {total_views:,} |",
        f"| VirusTotal clean / flagged | {clean:,} / {flagged:,} ({pending:,} pending) |",
        END,
    ]
    return "\n".join(rows)


def update(root: Path) -> int:
    readme = root / "README.md"
    if not readme.is_file():
        print("update_readme_stats: README.md not found", file=sys.stderr)
        return 1
    text = readme.read_text(encoding="utf-8")
    if START not in text or END not in text:
        print("update_readme_stats: STATS markers not found in README.md", file=sys.stderr)
        return 1
    table = build_table(root)
    updated = BLOCK_RE.sub(table, text, count=1)
    if updated != text:
        readme.write_text(updated, encoding="utf-8")
        print("update_readme_stats: updated README.md statistics table")
    else:
        print("update_readme_stats: README.md statistics table already up to date")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    return update(Path(args.root).resolve())


if __name__ == "__main__":
    sys.exit(main())
