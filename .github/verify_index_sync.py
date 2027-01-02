#!/usr/bin/env python3
"""Verify every per-module update.json agrees with json/modules.json.

Replaces a shell loop that spawned six `jq` subprocesses per module.
Exits non-zero if any module is missing or out of sync.
"""
import argparse
import json
import sys
from pathlib import Path


def _first_version(obj: dict) -> dict:
    versions = obj.get("versions") or []
    return versions[0] if versions and isinstance(versions[0], dict) else {}


def _norm(value) -> str:
    return "" if value is None else str(value)


def verify(root: Path) -> int:
    index_path = root / "json/modules.json"
    index = json.loads(index_path.read_text(encoding="utf-8"))
    by_id = {m.get("id"): m for m in (index.get("modules") or []) if isinstance(m, dict) and m.get("id")}

    failed = 0
    checked = 0
    for update_file in sorted((root / "modules").glob("*/update.json")):
        checked += 1
        upd = json.loads(update_file.read_text(encoding="utf-8"))
        module_id = upd.get("id") or update_file.parent.name
        mod = by_id.get(module_id)
        if mod is None:
            print(f"::error::Module {module_id} is missing from json/modules.json")
            failed += 1
            continue
        uv = _first_version(upd)
        mv = _first_version(mod)
        fields = ("version", "zipUrl", "sha256", "versionCode")
        if any(_norm(uv.get(k)) != _norm(mv.get(k)) for k in fields):
            print(f"::error::Module {module_id} out of sync with json/modules.json:")
            print(
                f"::error::  update.json: version={_norm(uv.get('version'))} "
                f"zip={_norm(uv.get('zipUrl'))} sha256={_norm(uv.get('sha256'))} "
                f"versionCode={_norm(uv.get('versionCode'))}"
            )
            print(
                f"::error::  modules.json: version={_norm(mv.get('version'))} "
                f"zip={_norm(mv.get('zipUrl'))} sha256={_norm(mv.get('sha256'))} "
                f"versionCode={_norm(mv.get('versionCode'))}"
            )
            failed += 1

    print(f"verified {checked} modules against json/modules.json ({failed} out of sync)")
    return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    return verify(Path(args.root).resolve())


if __name__ == "__main__":
    sys.exit(main())
