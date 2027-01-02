#!/usr/bin/env python3
"""Offline validation for static web assets and detached feed signatures."""
import base64
import json
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent


def check_sig(errors: list[str], data_rel: str, sig_rel: str, pub_key: Path) -> None:
    data_path = ROOT / data_rel
    sig_path = ROOT / sig_rel
    if not data_path.is_file() or not sig_path.is_file():
        errors.append(f"missing {data_rel} or {sig_rel}")
        return
    try:
        raw = base64.b64decode(sig_path.read_text(encoding="utf-8").strip(), validate=True)
    except Exception as exc:
        errors.append(f"{sig_rel}: invalid base64 ({exc})")
        return
    with tempfile.NamedTemporaryFile(prefix="sig_check_") as tmp:
        tmp.write(raw)
        tmp.flush()
        proc = subprocess.run(
            ["openssl", "dgst", "-sha256", "-verify", str(pub_key), "-signature", tmp.name, str(data_path)],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            errors.append(f"{sig_rel}: signature does not verify {data_rel}")


def main() -> int:
    errors: list[str] = []

    manifest_path = ROOT / "manifest.webmanifest"
    if manifest_path.is_file():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            for key in ("name", "short_name", "start_url", "display", "icons"):
                if not manifest.get(key):
                    errors.append(f"manifest.webmanifest: missing {key!r}")
        except (OSError, ValueError) as exc:
            errors.append(f"manifest.webmanifest: invalid JSON ({exc})")
    else:
        errors.append("manifest.webmanifest: missing")

    for xml_rel in ("sitemap.xml", "feed.xml"):
        xml_path = ROOT / xml_rel
        if xml_path.is_file():
            try:
                ET.parse(xml_path)
            except ET.ParseError as exc:
                errors.append(f"{xml_rel}: invalid XML ({exc})")
        else:
            errors.append(f"{xml_rel}: missing")

    pub_key = ROOT / "keys/feed-public.pem"
    if not pub_key.is_file():
        errors.append("keys/feed-public.pem: missing")
    elif shutil.which("openssl"):
        check_sig(errors, "json/modules.json", "json/modules.sig", pub_key)
        check_sig(errors, "json/vt.json", "json/vt.sig", pub_key)

    if errors:
        for err in errors:
            print(f"::error::{err}")
        return 1
    print("static assets and signatures check ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
