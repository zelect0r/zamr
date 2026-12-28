#!/usr/bin/env python3
"""Generate a weekly digest Markdown file summarizing index activity."""
import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path


def iso_week_prefix(dt):
    """Return e.g. '2026-W52' using ISO year/week."""
    iso = dt.isocalendar()
    return f"{iso[0]}-W{iso[1]:02d}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    root = Path(args.root)

    try:
        index = json.loads((root / "json/modules.json").read_text())
        modules = index.get("modules", [])
    except Exception:
        modules = []

    try:
        downloads = json.loads((root / "json/downloads.json").read_text()).get("downloads", {})
    except Exception:
        downloads = {}

    try:
        vt = json.loads((root / "json/vt.json").read_text()).get("results", {})
    except Exception:
        vt = {}

    clean = sum(1 for r in vt.values() if isinstance(r, dict) and r.get("status") == "clean")
    flagged = sum(1 for r in vt.values() if isinstance(r, dict) and r.get("status") == "flagged")
    total = len(vt)

    now = datetime.now(timezone.utc)
    week_ago = now - timedelta(days=7)

    updated = []
    for m in modules:
        versions = m.get("versions") or []
        if not versions:
            continue
        v0 = versions[0]
        ts = v0.get("timestamp") or 0
        try:
            ts = float(ts)
        except Exception:
            continue
        if ts and ts >= week_ago.timestamp():
            updated.append((m.get("name") or m.get("id"), m.get("homepage") or "", v0.get("version") or ""))

    updated.sort(key=lambda x: x[0].lower())

    prefix = iso_week_prefix(now)
    lines = [
        f"# Weekly digest {prefix}",
        "",
        f"Generated automatically on {now.strftime('%Y-%m-%d %H:%M UTC')} from the live index.",
        "",
        "## Overview",
        "",
        f"- Modules: **{len(modules)}**",
        f"- Modules with tracked downloads: **{sum(1 for v in downloads.values() if v)}**",
        f"- VirusTotal: **{clean}/{total} clean**" + (f", **{flagged} flagged**" if flagged else ""),
        "",
        "## Updated this week",
        "",
    ]
    if updated:
        for name, url, version in updated:
            link = f"[{name}]({url})" if url else name
            line = f"- {link} — {version}"
            lines.append(line)
    else:
        lines.append("- No module releases were updated this week.")
    lines.append("")

    out_dir = root / "docs" / "weekly"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{prefix}.md"
    out.write_text("\n".join(lines))
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
