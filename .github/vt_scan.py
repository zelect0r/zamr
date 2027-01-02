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
# Release ZIP URLs are immutable, so a clean/flagged VT URL report stays valid.
# Keep a long TTL to avoid burning VT quota on unchanged releases; --force overrides.
DEFAULT_TTL = 30 * 86400  # 30 days for clean/flagged
DEFAULT_PENDING_COOLDOWN = 1800  # 30 min before re-checking submitted/pending URLs
REQUEST_INTERVAL = 15  # VT public API: 4 requests/minute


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


def result_from_attrs(attrs, gui, checked_at):
    stats = normalize_stats(attrs.get('last_analysis_stats') or {})
    status = status_from_stats(stats)
    return {
        'status': status,
        'stats': stats,
        'url': gui,
        'scanned_at': attrs.get('last_analysis_date') or 0,
        'checked_at': checked_at,
    }, status != 'pending'


def result_from_submission(gui, checked_at):
    """Map a fresh URL submission response to a pending/cached result."""
    # POST /urls returns an analysis object; the full URL report is usually not
    # ready immediately, so mark as pending and let the normal cooldown pick it up.
    return {
        'status': 'pending',
        'stats': normalize_stats({}),
        'url': gui,
        'scanned_at': 0,
        'checked_at': checked_at,
    }


def fetch_or_submit(url, key):
    uid = vt_url_id(url)
    gui = vt_gui_url(url)
    status, payload = req('GET', f'/urls/{uid}', key)
    if status == 200:
        attrs = ((payload.get('data') or {}).get('attributes') or {})
        result, consumed = result_from_attrs(attrs, gui, int(time.time()))
        return result, consumed, False
    if status == 404:
        s2, p2 = req('POST', '/urls', key, {'url': url})
        checked_at = int(time.time())
        if s2 in (200, 201):
            # A fresh submission is analyzed asynchronously; don't spend another
            # request in the same tight loop. Re-check after pending_cooldown.
            return result_from_submission(gui, checked_at), True, True
        if s2 == 429:
            return {'status': 'rate_limited', 'stats': normalize_stats({}), 'url': gui, 'scanned_at': 0, 'checked_at': checked_at}, True, True
        return {'status': 'error', 'stats': normalize_stats({}), 'url': gui, 'scanned_at': 0, 'checked_at': checked_at, 'error': str(p2)[:200]}, True, True
    if status == 429:
        return {'status': 'rate_limited', 'stats': normalize_stats({}), 'url': gui, 'scanned_at': 0, 'checked_at': int(time.time())}, True, False
    return {'status': 'error', 'stats': normalize_stats({}), 'url': gui, 'scanned_at': 0, 'checked_at': int(time.time()), 'error': str(payload)[:200]}, True, False


def is_fresh(info, now, ttl, pending_cooldown=DEFAULT_PENDING_COOLDOWN):
    if not isinstance(info, dict):
        return False
    status = info.get('status')
    if status not in ('clean', 'flagged', 'pending'):
        return False
    checked = info.get('checked_at') or 0
    try:
        checked = float(checked)
    except Exception:
        return False
    if checked <= 0:
        return False
    age = now - checked
    if status == 'pending':
        return age < pending_cooldown
    # Clean/flagged reports for immutable release URLs stay valid for ttl.
    # Keep old cache entries without scanned_at fresh to avoid a one-time
    # re-scan storm; they will refresh naturally on --force or ttl expiry.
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
    _ = existing_updated  # kept for backward-compat migration below

    now = int(time.time())
    print(f'Found {len(urls)} latest release URLs')
    # Drop entries whose zipUrl is no longer referenced by the current index so
    # stale results do not accumulate (the front-end counts only current URLs).
    results = {}
    for u, info in existing.items():
        if u not in seen or not isinstance(info, dict):
            continue
        # Backward compat: old cache entries may lack checked_at. Use
        # scanned_at/updated timestamp so we don't trigger a one-time rescan
        # storm of already-known clean/flagged immutable URLs.
        if not info.get('checked_at'):
            fallback = info.get('scanned_at') or existing_updated
            if fallback:
                info['checked_at'] = int(fallback)
        results[u] = info
    removed_stale = len(existing) - len(results)
    submitted = 0
    failed = 0
    rate_limited = 0
    skipped = 0
    queried = 0
    requests_made = 0

    for i, (mid, url) in enumerate(urls, 1):
        if not args.force and is_fresh(results.get(url), now, args.ttl, args.pending_cooldown):
            skipped += 1
            stats = results[url].get('stats') or {}
            print(f'[{i}/{len(urls)}] {mid}: cached {results[url].get("status")} {stats.get("malicious",0)}/{stats.get("total",0)}')
            continue

        # Only sleep after real VT requests, not after cache hits.
        if requests_made > 0:
            time.sleep(REQUEST_INTERVAL)

        queried += 1
        result, consumed, did_submit = fetch_or_submit(url, key)
        requests_made += 1 if consumed else 0
        if result.get('status') == 'rate_limited':
            rate_limited += 1
            print(f'[{i}/{len(urls)}] {mid}: rate limited, sleeping 60s')
            time.sleep(60)
            result, consumed, did_submit = fetch_or_submit(url, key)
            requests_made += 1 if consumed else 0
        if did_submit and result.get('status') == 'pending':
            submitted += 1
        if result.get('status') == 'error':
            failed += 1
        results[url] = result
        stats = result.get('stats') or {}
        print(f'[{i}/{len(urls)}] {mid}: {result.get("status")} {stats.get("malicious",0)}/{stats.get("total",0)}')

    out = {
        'updated': now,
        'results': results,
    }
    if queried == 0 and removed_stale == 0 and out_path.exists():
        print(
            f'queried={queried} skipped={skipped} submitted={submitted} failed={failed} '
            f'rate_limited={rate_limited} removed_stale={removed_stale} unchanged={out_path}'
        )
        return 0

    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n')
    print(
        f'queried={queried} skipped={skipped} submitted={submitted} failed={failed} '
        f'rate_limited={rate_limited} removed_stale={removed_stale} wrote={out_path}'
    )
    return 0


if __name__ == '__main__':
    sys.exit(main())
