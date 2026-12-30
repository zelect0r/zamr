#!/usr/bin/env python3
import argparse
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

VT = 'https://www.virustotal.com/api/v3'
DEFAULT_TTL = 86400  # 24 h
DEFAULT_PENDING_COOLDOWN = 1800  # 30 min before re-checking submitted URLs


def req(method, path, key, data=None):
    headers = {'x-apikey': key, 'Accept': 'application/json', 'User-Agent': 'zamr-vt-scan'}
    body = None
    if data is not None:
        body = urllib.parse.urlencode(data).encode()
        headers['Content-Type'] = 'application/x-www-form-urlencoded'
    r = urllib.request.Request(VT + path, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(r, timeout=60) as resp:
            raw = resp.read()
            return resp.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        raw = e.read().decode(errors='ignore')
        try:
            payload = json.loads(raw) if raw else {}
        except Exception:
            payload = {'error': raw[:500]}
        return e.code, payload


def vt_url_id(url):
    return base64.urlsafe_b64encode(url.encode()).decode().rstrip('=')


def vt_gui_url(url):
    return f'https://www.virustotal.com/gui/url/{vt_url_id(url)}'


def normalize_stats(stats):
    out = {}
    for k in ('malicious', 'suspicious', 'harmless', 'undetected', 'timeout'):
        try:
            out[k] = int(stats.get(k, 0) or 0)
        except Exception:
            out[k] = 0
    out['total'] = sum(out.values())
    return out


def status_from_stats(stats):
    if stats.get('malicious', 0) > 0 or stats.get('suspicious', 0) > 0:
        return 'flagged'
    if stats.get('total', 0) > 0:
        return 'clean'
    return 'pending'


def fetch_or_submit(url, key):
    uid = vt_url_id(url)
    gui = vt_gui_url(url)
    status, payload = req('GET', f'/urls/{uid}', key)
    if status == 200:
        attrs = ((payload.get('data') or {}).get('attributes') or {})
        stats = normalize_stats(attrs.get('last_analysis_stats') or {})
        result = {
            'status': status_from_stats(stats),
            'stats': stats,
            'url': gui,
            'scanned_at': attrs.get('last_analysis_date') or 0,
            'checked_at': int(time.time()),
        }
        return result, False
    if status == 404:
        s2, p2 = req('POST', '/urls', key, {'url': url})
        if s2 in (200, 201):
            return {'status': 'pending', 'stats': normalize_stats({}), 'url': gui, 'scanned_at': 0, 'checked_at': int(time.time())}, True
        if s2 == 429:
            return {'status': 'rate_limited', 'stats': normalize_stats({}), 'url': gui, 'scanned_at': 0, 'checked_at': int(time.time())}, True
        return {'status': 'error', 'stats': normalize_stats({}), 'url': gui, 'scanned_at': 0, 'checked_at': int(time.time()), 'error': str(p2)[:200]}, True
    if status == 429:
        return {'status': 'rate_limited', 'stats': normalize_stats({}), 'url': gui, 'scanned_at': 0, 'checked_at': int(time.time())}, False
    return {'status': 'error', 'stats': normalize_stats({}), 'url': gui, 'scanned_at': 0, 'checked_at': int(time.time()), 'error': str(payload)[:200]}, False


def is_fresh(info, now, ttl, pending_cooldown=DEFAULT_PENDING_COOLDOWN):
    if not info or info.get('status') not in ('clean', 'flagged', 'pending'):
        return False
    checked = info.get('checked_at') or 0
    try:
        checked = float(checked)
    except Exception:
        return False
    if checked <= 0:
        return False
    age = now - checked
    if info.get('status') == 'pending':
        return age < pending_cooldown
    return age < ttl


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', default=Path(__file__).resolve().parent.parent)
    parser.add_argument('--ttl', type=int, default=DEFAULT_TTL, help='Cache TTL in seconds (default: 86400)')
    parser.add_argument('--pending-cooldown', type=int, default=DEFAULT_PENDING_COOLDOWN,
                        help='Seconds to wait before re-checking pending URLs (default: 1800)')
    parser.add_argument('--force', action='store_true', help='Ignore cached results and re-check every URL')
    args = parser.parse_args()
    root = Path(args.root)

    key = os.environ.get('VT_API_KEY', '').strip()
    if not key:
        print('VT_API_KEY not set; skipping.')
        return 0

    index = json.loads((root / 'json/modules.json').read_text())
    urls = []
    seen = set()
    for m in index.get('modules', []):
        v = (m.get('versions') or [{}])[0]
        u = (v.get('zipUrl') or '').strip()
        if u and u not in seen:
            seen.add(u)
            urls.append((m.get('id'), u))

    out_path = root / 'json/vt.json'
    existing = {}
    existing_updated = 0
    if out_path.exists():
        try:
            payload = json.loads(out_path.read_text())
            existing = payload.get('results') or {}
            existing_updated = int(payload.get('updated') or 0)
        except Exception:
            existing = {}

    # Legacy entries predate checked_at: treat the file's update time as their
    # check time so the first cached run does not burn quota re-fetching all 70.
    for info in existing.values():
        if isinstance(info, dict) and not info.get('checked_at') and existing_updated:
            info['checked_at'] = existing_updated

    now = int(time.time())
    print(f'Found {len(urls)} latest release URLs')
    # Drop entries whose zipUrl is no longer referenced by the current index so
    # stale results do not accumulate (the front-end counts only current URLs).
    results = {u: info for u, info in existing.items() if u in seen}
    submitted = 0
    failed = 0
    rate_limited = 0
    skipped = 0
    queried = 0

    for i, (mid, url) in enumerate(urls, 1):
        if not args.force and is_fresh(results.get(url), now, args.ttl, args.pending_cooldown):
            skipped += 1
            stats = results[url].get('stats') or {}
            print(f'[{i}/{len(urls)}] {mid}: cached {stats.get("malicious",0)}/{stats.get("total",0)}')
            continue
        queried += 1
        result, did_submit = fetch_or_submit(url, key)
        if result.get('status') == 'rate_limited':
            rate_limited += 1
            print(f'[{i}/{len(urls)}] {mid}: rate limited, sleeping 60s')
            time.sleep(60)
            result, did_submit = fetch_or_submit(url, key)
        if did_submit and result.get('status') in ('pending',):
            submitted += 1
        if result.get('status') == 'error':
            failed += 1
        results[url] = result
        stats = result.get('stats') or {}
        print(f'[{i}/{len(urls)}] {mid}: {result.get("status")} {stats.get("malicious",0)}/{stats.get("total",0)}')
        # VT public API: 4 requests/minute. Sleep between actual requests only.
        time.sleep(15)

    out = {
        'updated': now,
        'results': results,
    }
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n')
    print(f'queried={queried} skipped={skipped} submitted={submitted} failed={failed} rate_limited={rate_limited} wrote={out_path}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
