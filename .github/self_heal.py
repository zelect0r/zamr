#!/usr/bin/env python3
"""Minimal, idempotent self-healing for the zamr MMRL repository.

Only touches files when something is demonstrably broken:
  * corrupted json/modules.json -> restore newest valid revision from git
  * missing/invalid ``track`` object in an index entry
  * index <-> enabled modules/*/track.json drift
  * out-of-range versionCode, bad version order, self-hosted github.io ZIPs
  * broken/missing SVG badges or RSS feed
  * stale json/modules.sig (reported; the workflow re-signs it)

A healthy repository produces zero file changes and zero fixes.
"""
import argparse
import base64
import copy
import json
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path

INT32_MIN = -2147483648
INT32_MAX = 2147483647


def log(msg):
    print(f"[self-heal] {msg}", flush=True)


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args],
                          capture_output=True, text=True, check=False)


def load_json(path):
    try:
        return json.loads(path.read_text())
    except Exception as exc:
        log(f"invalid JSON: {path} ({exc})")
        return None


def valid_index(data, min_modules=1):
    return (isinstance(data, dict)
            and isinstance(data.get("modules"), list)
            and len(data["modules"]) >= min_modules
            and all(isinstance(m, dict) and m.get("id") and isinstance(m.get("versions"), list)
                    for m in data["modules"]))


def track_files(root):
    tracks, updates = {}, {}
    for f in sorted((root / "modules").glob("*/track.json")):
        d = load_json(f)
        if isinstance(d, dict) and d.get("id") and d.get("enable", True):
            tracks[d["id"]] = d
    for f in sorted((root / "modules").glob("*/update.json")):
        d = load_json(f)
        if isinstance(d, dict) and d.get("id"):
            updates[d["id"]] = d
    return tracks, updates


def canonical_track(mid, track):
    """MMRL-native track object, matching what mmrl-util publishes."""
    source = track.get("source") or track.get("homepage") or ""
    update_to = track.get("update_to") or (source + ".git" if source else "")
    return {"source": source, "update_to": update_to, "type": "GIT", "name": mid}


def track_ok(entry):
    """Accept both MMRL-native and build_metadata track schemas."""
    t = entry.get("track")
    if not isinstance(t, dict) or not t.get("type"):
        return False
    return (bool(t.get("source") or t.get("update_to"))
            or (bool(t.get("added")) and bool(t.get("build_metadata"))))


def clamp_code(code):
    try:
        value = int(code)
    except (TypeError, ValueError):
        return 1
    if INT32_MIN <= value <= INT32_MAX:
        return value
    return (value & 0x7FFFFFFF) or 1


def entry_from_tracks(mid, track, update):
    versions = copy.deepcopy((update or {}).get("versions") or [])
    versions = [v for v in versions if isinstance(v, dict)
                and "github.io" not in str(v.get("zipUrl", "")).lower()]
    versions.sort(key=lambda v: float(v.get("timestamp") or 0), reverse=True)
    newest = versions[0] if versions else {}
    homepage = track.get("source") or track.get("homepage") or track.get("update_to", "").removesuffix(".git")
    return {
        "id": mid,
        "name": track.get("name") or mid,
        "version": newest.get("version", "unknown"),
        "versionCode": clamp_code(newest.get("versionCode", 1)),
        "author": homepage.rstrip("/").split("/")[-2] if "/" in homepage else mid,
        "description": track.get("description") or f"{mid} Magisk module",
        "added": int(track.get("added") or 1782357243),
        "category": track.get("category") or "Utility",
        "categories": track.get("categories") or [track.get("category") or "Utility", "Magisk"],
        "homepage": homepage,
        "license": track.get("license") or "Unknown",
        "verified": bool(track.get("verified", False)),
        "track": canonical_track(mid, track),
        "versions": versions,
    }


def restore_corrupt_index(root, index_path, expected_count):
    log("json/modules.json is corrupted; searching git history")
    hist = git(root, "log", "--format=%H", "-n", "80", "--", "json/modules.json")
    for sha in hist.stdout.split():
        blob = git(root, "show", f"{sha}:json/modules.json")
        if blob.returncode != 0:
            continue
        try:
            data = json.loads(blob.stdout)
        except Exception:
            continue
        if valid_index(data, max(1, expected_count // 2)):
            log(f"restored from {sha[:9]}")
            index_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
            return data
    base = {"name": "zamr", "metadata": {"version": 1, "timestamp": int(time.time())}, "modules": []}
    index_path.write_text(json.dumps(base, ensure_ascii=False, indent=2) + "\n")
    return base


def repair_index(root, index_path, fixes, dry_run=False):
    tracks, updates = track_files(root)
    data = load_json(index_path)
    if not valid_index(data):
        fixes.append("restored corrupted json/modules.json")
        if dry_run:
            return False
        data = restore_corrupt_index(root, index_path, len(tracks))
    if not valid_index(data):
        fixes.append("UNRESOLVED: could not recover json/modules.json")
        return False

    original_text = index_path.read_text()
    modules = data["modules"]
    seen = set()
    deduped = []
    for m in modules:
        mid = m.get("id")
        if mid not in tracks or mid in seen:
            fixes.append(f"removed stale/duplicate index entry: {mid}")
            continue
        seen.add(mid)
        deduped.append(m)
    for mid in sorted(set(tracks) - seen):
        deduped.append(entry_from_tracks(mid, tracks[mid], updates.get(mid)))
        fixes.append(f"added missing index entry: {mid}")
    data["modules"] = deduped

    for m in deduped:
        mid = m["id"]
        if not track_ok(m):
            m["track"] = canonical_track(mid, tracks[mid])
            fixes.append(f"repaired track object: {mid}")
        versions = m.get("versions") or []
        if not versions and (updates.get(mid) or {}).get("versions"):
            versions = copy.deepcopy(updates[mid]["versions"])
            m["versions"] = versions
            fixes.append(f"restored versions from update.json: {mid}")
        fixed_order = False
        for v in versions:
            code = clamp_code(v.get("versionCode", 1))
            if code != v.get("versionCode"):
                v["versionCode"] = code
                fixes.append(f"clamped versionCode: {mid}")
            url = str(v.get("zipUrl") or "")
            if "github.io" in url.lower():
                fallback = next((x.get("zipUrl") for x in (updates.get(mid) or {}).get("versions", [])
                                 if "github.io" not in str(x.get("zipUrl", "")).lower()), None)
                if fallback:
                    v["zipUrl"] = fallback
                    fixes.append(f"replaced self-hosted ZIP link: {mid}")
        if len(versions) > 1:
            ordered = sorted(versions, key=lambda v: float(v.get("timestamp") or 0), reverse=True)
            if ordered != versions:
                m["versions"] = ordered
                fixed_order = True
                fixes.append(f"reordered versions newest-first: {mid}")
        if versions:
            newest = versions[0]
            code = clamp_code(m.get("versionCode", newest.get("versionCode", 1)))
            if m.get("versionCode") != code:
                m["versionCode"] = code
                fixes.append(f"clamped top-level versionCode: {mid}")
            if not m.get("version"):
                m["version"] = newest.get("version", "unknown")
                fixes.append(f"restored missing version: {mid}")

    rendered = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if dry_run:
        return rendered != original_text
    if rendered != original_text:
        index_path.write_text(rendered)
        return True
    return False


def check_signature(root, fixes, data_rel="json/modules.json", sig_rel="json/modules.sig"):
    sig, pub = root / sig_rel, root / "keys/feed-public.pem"
    if not (root / data_rel).exists():
        return True
    if not sig.exists() or not pub.exists():
        fixes.append(f"UNRESOLVED: missing {sig_rel} or keys/feed-public.pem")
        return False
    try:
        raw = base64.b64decode(sig.read_text().strip(), validate=True)
    except Exception:
        fixes.append(f"UNRESOLVED: {sig_rel} is not valid base64")
        return False
    with tempfile.NamedTemporaryFile(prefix="self_heal_sig_", delete=True) as tmp:
        tmp.write(raw)
        tmp.flush()
        ok = subprocess.run(
            ["openssl", "dgst", "-sha256", "-verify", str(pub),
             "-signature", tmp.name, str(root / data_rel)],
            capture_output=True, check=False,
        ).returncode == 0
    if not ok:
        fixes.append(f"stale {sig_rel} (workflow will re-sign)")
    return ok


def check_xml(path):
    try:
        ET.parse(path)
        return True
    except Exception:
        return False


def main():
    parser = argparse.ArgumentParser(description="Idempotent self-healing for the zamr repository")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--check", action="store_true", help="report only, do not modify files")
    args = parser.parse_args()
    root = args.root.resolve()
    fixes = []
    index_path = root / "json/modules.json"

    if args.check:
        data = load_json(index_path)
        tracks, _ = track_files(root)
        bad_tracks = [m["id"] for m in (data or {}).get("modules", [])
                      if isinstance(m, dict) and not track_ok(m)]
        print(json.dumps({
            "valid_index": valid_index(data),
            "modules": len((data or {}).get("modules", [])),
            "enabled_tracks": len(tracks),
            "invalid_track_objects": bad_tracks,
            "signature_ok": check_signature(root, fixes),
            "vt_signature_ok": check_signature(root, fixes, "json/vt.json", "json/vt.sig"),
            "fixes": fixes,
        }, indent=2))
        return 0 if valid_index(data) and not bad_tracks and not fixes else 1

    changed = repair_index(root, index_path, fixes)
    sig_ok = check_signature(root, fixes)
    vt_sig_ok = check_signature(root, fixes, "json/vt.json", "json/vt.sig")
    broken_json = [str(p.relative_to(root))
                   for p in sorted(root.glob("modules/*/*.json")) + sorted((root / "json").glob("*.json"))
                   if p.name != "modules.json" and load_json(p) is None]
    if broken_json:
        fixes.append(f"UNRESOLVED: invalid JSON in {', '.join(broken_json)}")

    badges = sorted((root / "assets/badges").rglob("*.svg"))
    if len(badges) < 10 or any(not check_xml(b) for b in badges):
        subprocess.run([sys.executable, str(root / ".github/gen_badges.py"), "--root", str(root)], check=True)
        fixes.append("regenerated broken SVG badges")
    feed = root / "feed.xml"
    if feed.exists() and not check_xml(feed):
        subprocess.run([sys.executable, str(root / ".github/gen_rss.py"), "--root", str(root)], check=True)
        fixes.append("regenerated broken feed.xml")

    unresolved = [f for f in fixes if f.startswith("UNRESOLVED")]
    print(json.dumps({"index_changed": changed, "signature_ok": sig_ok,
                      "vt_signature_ok": vt_sig_ok,
                      "fixes": fixes, "unresolved": unresolved}, indent=2))
    return 1 if unresolved else 0


if __name__ == "__main__":
    sys.exit(main())
