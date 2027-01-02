#!/usr/bin/env python3
"""Verify live GitHub Pages endpoints and detached feed signatures."""
import argparse
import base64
import json
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

BASE_URL = "https://zelect0r.github.io/zamr"
TIMEOUT = 20
UA = "Mozilla/5.0 (compatible; zamr-pages-health/1.0)"
ENDPOINTS = (
    "/",
    "/index.html",
    "/json/modules.json",
    "/json/modules.sig",
    "/json/vt.json",
    "/json/vt.sig",
    "/feed.xml",
    "/sw.js",
    "/manifest.webmanifest",
    "/sitemap.xml",
)


def fetch(path: str):
    url = BASE_URL + path
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return path, resp.status, resp.read(), None
    except urllib.error.HTTPError as exc:
        return path, exc.code, b"", str(exc)
    except (urllib.error.URLError, OSError, ValueError) as exc:
        return path, 0, b"", str(exc)


def verify_sig(label: str, pub_key: Path, payload: bytes, sig_b64: bytes) -> str | None:
    try:
        raw_sig = base64.b64decode(sig_b64.strip(), validate=True)
    except Exception as exc:
        return f"{label}: signature is not valid base64 ({exc})"
    with tempfile.NamedTemporaryFile(prefix="pages_data_") as df, tempfile.NamedTemporaryFile(
        prefix="pages_sig_"
    ) as sf:
        df.write(payload)
        df.flush()
        sf.write(raw_sig)
        sf.flush()
        proc = subprocess.run(
            ["openssl", "dgst", "-sha256", "-verify", str(pub_key), "-signature", sf.name, df.name],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            return f"{label}: live signature verification failed ({proc.stderr.strip()})"
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    root = Path(args.root).resolve()

    bodies: dict[str, bytes] = {}
    errors: list[str] = []

    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = [pool.submit(fetch, p) for p in ENDPOINTS]
        for fut in as_completed(futures):
            path, status, body, err = fut.result()
            if status == 200 and body:
                bodies[path] = body
                print(f"ok   {path} (HTTP {status}, {len(body)} bytes)")
            else:
                errors.append(f"{path}: HTTP {status} {err or '(empty body)'}")
                print(f"::error::{path}: HTTP {status} {err or '(empty body)'}")

    for xml_path in ("/feed.xml", "/sitemap.xml"):
        if xml_path in bodies:
            try:
                ET.fromstring(bodies[xml_path])
            except ET.ParseError as exc:
                errors.append(f"{xml_path}: invalid XML ({exc})")

    for json_path in ("/json/modules.json", "/json/vt.json", "/manifest.webmanifest"):
        if json_path in bodies:
            try:
                json.loads(bodies[json_path].decode("utf-8"))
            except (UnicodeDecodeError, ValueError) as exc:
                errors.append(f"{json_path}: invalid JSON ({exc})")

    pub_key = root / "keys/feed-public.pem"
    if not pub_key.is_file():
        errors.append("keys/feed-public.pem missing locally")
    else:
        for data_path, sig_path in (
            ("/json/modules.json", "/json/modules.sig"),
            ("/json/vt.json", "/json/vt.sig"),
        ):
            if data_path in bodies and sig_path in bodies:
                err = verify_sig(data_path, pub_key, bodies[data_path], bodies[sig_path])
                if err:
                    errors.append(err)
                else:
                    print(f"ok   signature {data_path} verified against keys/feed-public.pem")

    if errors:
        for err in errors:
            print(f"::error::{err}")
        return 1
    print(f"pages health ok ({len(ENDPOINTS)} endpoints)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
