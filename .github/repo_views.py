#!/usr/bin/env python3
"""Accumulate GitHub traffic views into a persistent all-time counter.

The GitHub Traffic API only exposes the last 14 days. This script stores each
day's count/uniques in an archive and maintains cumulative totals, so the
published badge can show *all* views, not just the 14-day window.
"""
import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', required=True, help='Raw API response JSON file')
    parser.add_argument('--output', required=True, help='Output json/repo_views.json path')
    args = parser.parse_args()

    payload = json.loads(Path(args.input).read_text())
    out_path = Path(args.output)

    archive = {}
    history = {}
    if out_path.exists():
        try:
            old = json.loads(out_path.read_text())
            archive = old.get('daily') or {}
            history = old.get('history') or {}
        except Exception:
            archive = {}
            history = {}

    total_views = sum(int(v.get('count') or 0) for v in archive.values())
    total_uniques = sum(int(v.get('uniques') or 0) for v in archive.values())

    for day in payload.get('views') or []:
        ts = day.get('timestamp')
        c = int(day.get('count') or 0)
        u = int(day.get('uniques') or 0)
        if ts and ts not in archive and c >= 0:
            archive[ts] = {'count': c, 'uniques': u}
            total_views += c
            total_uniques += u

    history[datetime.now(timezone.utc).date().isoformat()] = total_views

    out = {
        'count': int(payload.get('count') or 0),
        'uniques': int(payload.get('uniques') or 0),
        'total_views': total_views,
        'total_uniques': total_uniques,
        'updated': int(time.time()),
        'daily': archive,
        'history': history,
    }
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n')
    print(f'total_views={total_views} total_uniques={total_uniques} days={len(archive)}')


if __name__ == '__main__':
    main()
