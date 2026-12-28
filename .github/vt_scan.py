#!/usr/bin/env python3
import base64, json, os, sys, time, urllib.request, urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VT = 'https://www.virustotal.com/api/v3'

def req(method, path, key, data=None):
    headers = {'x-apikey': key, 'Accept': 'application/json'}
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
        return e.code, {'error': raw[:500]}

def vt_url_id(url):
    return base64.urlsafe_b64encode(url.encode()).decode().rstrip('=')

def main():
    key = os.environ.get('VT_API_KEY', '').strip()
    if not key:
        print('VT_API_KEY not set; skipping.')
        return 0
    index = json.loads((ROOT / 'json/modules.json').read_text())
    urls = []
    seen = set()
    for m in index.get('modules', []):
        v = (m.get('versions') or [{}])[0]
        u = (v.get('zipUrl') or '').strip()
        if u and u not in seen:
            seen.add(u); urls.append((m.get('id'), u))
    print(f'Found {len(urls)} latest release URLs')
    submitted = 0
    failed = 0
    for mid, url in urls:
        # submit/rescan URL
        status, payload = req('POST', '/urls', key, {'url': url})
        if status in (200, 201):
            submitted += 1
            print(f'[{mid}] submitted')
        elif status == 429:
            print(f'[{mid}] rate limited, sleeping 60s')
            time.sleep(60)
            status, payload = req('POST', '/urls', key, {'url': url})
            if status in (200,201):
                submitted += 1
                print(f'[{mid}] submitted (retry)')
            else:
                failed += 1
                print(f'[{mid}] failed after retry: {status}')
        else:
            failed += 1
            print(f'[{mid}] submit failed: {status} {payload}')
        # VirusTotal public API allows 4 requests/min; be conservative
        time.sleep(15)
    print(f'submitted={submitted} failed={failed}')
    return 0 if failed == 0 else 1

if __name__ == '__main__':
    sys.exit(main())
