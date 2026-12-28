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
        }
        return result, False
    if status == 404:
        s2, p2 = req('POST', '/urls', key, {'url': url})
        if s2 in (200, 201):
            return {'status': 'pending', 'stats': normalize_stats({}), 'url': gui, 'scanned_at': 0}, True
        if s2 == 429:
            return {'status': 'rate_limited', 'stats': normalize_stats({}), 'url': gui, 'scanned_at': 0}, True
        return {'status': 'error', 'stats': normalize_stats({}), 'url': gui, 'scanned_at': 0, 'error': str(p2)[:200]}, True
    if status == 429:
        return {'status': 'rate_limited', 'stats': normalize_stats({}), 'url': gui, 'scanned_at': 0}, False
    return {'status': 'error', 'stats': normalize_stats({}), 'url': gui, 'scanned_at': 0, 'error': str(payload)[:200]}, False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', default=Path(__file__).resolve().parent.parent)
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
    if out_path.exists():
        try:
            existing = json.loads(out_path.read_text()).get('results') or {}
        except Exception:
            existing = {}

    print(f'Found {len(urls)} latest release URLs')
    results = dict(existing)
    submitted = 0
    failed = 0
    rate_limited = 0

    for i, (mid, url) in enumerate(urls, 1):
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
        # VT public API: 4 requests/minute. Sleep between requests.
        time.sleep(15)

    out = {
        'updated': int(time.time()),
        'results': results,
    }
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n')
    print(f'submitted={submitted} failed={failed} rate_limited={rate_limited} wrote={out_path}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
