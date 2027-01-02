#!/usr/bin/env python3
"""Rewrite MMRL module download URLs to direct upstream release URLs.

mmrl-util's `sync` + `index` re-hosts every module ZIP on this repository's
GitHub Pages (base_url/modules/<id>/<file>.zip). Those ZIPs are never
committed (they are *.zip and several exceed GitHub's 100 MB per-file limit),
so the generated links are broken (404) and modules cannot be installed or
updated.

This script mutates the `zipUrl`/`size` of each module's newest version in
`modules/<id>/update.json` and `json/modules.json`, pointing them at the
canonical upstream release asset. Only version URLs are changed; all other
metadata produced by mmrl-util is left untouched.

Tracks that opt into `options.gitlab.all_versions` are rebuilt from their
GitLab project's release history, so every published build stays installable
instead of only the newest one.

It performs one GitHub REST request per module and needs no third-party
dependencies. Set GITHUB_TOKEN for a higher rate limit (the workflow provides
it automatically).

Run: python update_urls.py [--root /path/to/repo]
"""

import argparse
import json
import os
import re
import struct
import subprocess
import sys
import time
import zlib
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, unquote
from urllib.request import Request, urlopen

REPO_URL_RE = re.compile(
    r"(?:https?://github\.com/|git@github\.com:)([^/]+)/([^/.]+)(?:\.git)?"
)
GITLAB_REPO_URL_RE = re.compile(r"https?://gitlab\.com/([^/]+)/([^/?#]+)")
GITLAB_API = "https://gitlab.com/api/v4"
USER_AGENT = "zamr-updater"


def load_json(path: Path):
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def dump_json(path: Path, obj):
    with path.open("w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def api_get(url: str, token: str):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": USER_AGENT}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = Request(url, headers=headers)
    for attempt in range(3):
        try:
            with urlopen(req, timeout=60) as resp:
                return json.load(resp)
        except HTTPError as exc:
            if exc.code in (403, 429) and attempt < 2:
                try:
                    delay = float(exc.headers.get("Retry-After") or 0)
                except (TypeError, ValueError):
                    delay = 0.0
                time.sleep(max(delay, 2.0 * (attempt + 1)))
                continue
            raise


def repo_pair(update_to: str):
    m = REPO_URL_RE.match(update_to)
    if not m:
        return None
    return m.group(1), m.group(2)


def gitlab_repo_pair(url: str):
    m = GITLAB_REPO_URL_RE.match(url or "")
    if not m:
        return None
    repo = m.group(2)
    if repo.endswith(".git"):
        repo = repo[:-4]
    return m.group(1), repo


def version_code_from_tag(tag: str):
    """Map a release tag like `v1.0.5` to the module's versionCode (105)."""
    digits = re.findall(r"\d+", tag or "")
    return int("".join(digits)) if digits else 0


# MMRL/Moshi parse versionCode as a signed 32-bit Int and reject the whole
# feed if any module exceeds it, while Magisk/KernelSU module.prop files may
# carry larger build numbers (e.g. ReSuSFS 2305556867, YukI 4.8e10). Clamp
# when publishing so a single upstream release cannot take the whole
# repository offline. The original codes stay untouched in modules/<id>/update.json.
INT32_MIN = -(1 << 31)
INT32_MAX = (1 << 31) - 1


def sanitize_version_code(code, module_id="", version=""):
    if code is None:
        return None
    try:
        value = int(code)
    except (TypeError, ValueError):
        return None
    if value < INT32_MIN or value > INT32_MAX:
        print(
            f"  WARNING [{module_id}] versionCode {value} ({version}) "
            f"outside int32 range, clamping"
        )
        return INT32_MAX if value > INT32_MAX else INT32_MIN
    return value


def clamp_versions(versions, module_id=""):
    """Keep update.json codes inside int32 so they match the published index.

    MMRL parses versionCode as a signed 32-bit Int in both json/modules.json
    and per-module update.json. When an upstream module.prop or release tag
    carries a larger number, clamp both files identically instead of leaving
    them out of sync (the CI checks that the two agree on the newest version).
    """
    changed = False
    for version in versions or []:
        code = version.get("versionCode")
        safe = sanitize_version_code(code, module_id, version.get("version", ""))
        if safe is not None and safe != code:
            version["versionCode"] = safe
            changed = True
    return changed


def parse_timestamp(value: str):
    if not value:
        return int(time.time())
    try:
        return int(datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp())
    except ValueError:
        return int(time.time())


def head_size(url: str):
    headers = {"User-Agent": USER_AGENT}
    req = Request(url, method="HEAD", headers=headers)
    try:
        with urlopen(req, timeout=60) as resp:
            length = resp.headers.get("Content-Length")
            return int(length) if length else 0
    except (HTTPError, URLError, OSError, ValueError) as exc:
        print(f"  head error for {url}: {exc}")
        return 0


def fetch_gitlab_versions(owner: str, repo: str, module_id: str, variant: str = "default"):
    """Return every installable release of a GitLab project, newest first.

    GitLab hosts the release ZIPs as generic package links, so there is no
    GitHub-style release JSON to patch. We rebuild the full version list from
    the project's releases API instead, which also keeps older releases
    installable from MMRL.
    """
    project = quote(f"{owner}/{repo}", safe="")
    url = f"{GITLAB_API}/projects/{project}/releases?per_page=100"
    headers = {"Accept": "application/json", "User-Agent": USER_AGENT}
    try:
        with urlopen(Request(url, headers=headers), timeout=60) as resp:
            releases = json.load(resp)
    except (HTTPError, URLError, OSError) as exc:
        print(f"  gitlab error for {owner}/{repo}: {exc}")
        return []

    versions = []
    for release in releases:
        tag = release.get("tag_name") or ""
        links = (release.get("assets") or {}).get("links") or []
        assets = [
            {
                "name": link.get("name") or "",
                "url": link.get("url") or "",
                "updated_at": release.get("released_at") or release.get("created_at") or "",
            }
            for link in links
            if link.get("url")
        ]
        asset = pick_asset(module_id, assets, variant=variant)
        if asset is None:
            continue
        versions.append(
            {
                "timestamp": parse_timestamp(asset["updated_at"]),
                "version": tag,
                "versionCode": version_code_from_tag(tag),
                "zipUrl": asset["url"],
                "changelog": release.get("description") or "",
                "size": head_size(asset["url"]),
            }
        )

    # Sort by release time first: version codes derived from tags/commits are
    # synthetic and may collide with real (smaller) codes preserved from a
    # previously published module.prop, which would reorder newer releases
    # below older ones.
    versions.sort(key=lambda v: (v["timestamp"], v["versionCode"]), reverse=True)
    return versions


def module_keywords(module_id: str):
    """Substrings used to match a release asset to a module.

    Handles the common case where several modules are built from one upstream
    repository/release (e.g. j-hc/revanced-magisk-module serves both
    `music-morphe` and `youtube-morphe`), as well as ids that use underscores
    while upstream assets use hyphens (e.g. `hma_oss_zygisk`).
    """
    candidates = {
        module_id,
        module_id.replace("-", "_"),
        module_id.replace("_", "-"),
        module_id.replace("-", "").replace("_", ""),
    }
    return [k.lower() for k in candidates if k]


def module_tokens(module_id: str):
    """Significant words of a module id, split on separators.

    Used as a fallback when no id-derived keyword appears as a contiguous
    substring of an asset name, e.g. `opcamera_8t_9r` vs the asset
    `OPCamera-v1.1.10-8T-9R.zip` where the version sits between the brand and
    the device tokens. Returns all words of length >= 2; the caller requires
    every token to appear as its own word in the asset name.
    """
    parts = re.split(r"[^a-z0-9]+", module_id.lower())
    tokens = []
    for part in parts:
        if not part:
            continue
        # Also split at digit/letter boundaries so ids like `susfs4ksu`
        # yield their natural words (`susfs`, `ksu`) even without a
        # separator: upstream assets spell them apart
        # (`ksu_module_susfs_1.5.2+.zip`).
        pieces = re.split(r"(?<=[a-z])([0-9])(?=[a-z])", part)
        for p in pieces:
            if len(p) >= 2:
                tokens.append(p)
    return tokens


def pick_asset(
    module_id: str,
    assets,
    hint: str = "",
    variant: str = "default",
    require_module_match: bool = False,
):
    """Choose the best release asset for a module, preferring a brand match.

    An asset is only accepted when it actually matches the module (by
    id-derived keywords or, unless `require_module_match` is set, the
    previously tracked artifact name). Multi-app upstream repositories (e.g.
    j-hc/revanced-magisk-module publishes YouTube, YouTube Music, Reddit and
    Google Photos builds in one release) must NEVER fall back to an arbitrary
    sibling asset: when the dev releases only one app, every other module
    would otherwise be offered the foreign app as an update. Tracks that set
    `options.github.multi_app` require a module-keyword match (the hint is
    ignored) because their upstream asset names always carry the app prefix.
    """
    zips = [a for a in assets if (a.get("name") or "").lower().endswith(".zip")]
    if module_id.startswith("alwaysstrong"):
        # Releases ship three variants (default, -inject, -nopif) that only
        # differ in the fingerprint engine. Each track publishes exactly one
        # of them so all three are selectable in MMRL.
        if variant == "inject":
            zips = [a for a in zips if "-inject" in a["name"].lower()]
        elif variant == "nopif":
            zips = [a for a in zips if "-nopif" in a["name"].lower()]
        else:
            zips = [
                a
                for a in zips
                if "-inject" not in a["name"].lower() and "-nopif" not in a["name"].lower()
            ]
    if module_id == "hybrid_mount":
        # Releases ship a regular build and a dedicated Wear build; the track
        # must point at the normal (non-Wear) ZIP.
        non_wear = [a for a in zips if "wear" not in (a.get("name") or "").lower()]
        if non_wear:
            zips = non_wear
    if not zips:
        return None

    keywords = module_keywords(module_id)
    if hint and not require_module_match:
        keywords.append(unquote(hint).lower())
    scored = []
    for asset in zips:
        name = asset["name"].lower()
        # Upstream asset names may contain URL-encoded characters (e.g. '+' as
        # '%2B') while the hint was built from a previously published URL.
        name_decoded = unquote(name)
        score = 0
        if any(k in name or k in name_decoded for k in keywords):
            score += 100
            if module_id in ("music-morphe", "youtube-morphe") and (
                "-all" in name or "arm64" in name
            ):
                score += 5
        if "uninstall" in name:
            # Uninstaller archives are not installable module builds.
            score -= 50
        if "release" in name:
            score += 10
        elif "debug" in name:
            # Prefer release builds, debug zips can be much larger than the
            # release artifact for the very same tag (e.g. TA_enhanced).
            score -= 10
        elif score > 0 and "universal" in name:
            # Multi-arch upstreams publish one ZIP per target plus a universal
            # build. When several assets matched the module, prefer the
            # universal artifact so one download installs on every device.
            score += 1
        scored.append((score, asset.get("updated_at", ""), asset))

    scored.sort(key=lambda t: (t[0], t[1]), reverse=True)
    if scored[0][0] <= 0 and not require_module_match:
        # Substring matching failed: upstream may name assets with the version
        # between the brand and device tokens (e.g. OPCamera-v1.1.10-8T-9R.zip
        # for `opcamera_8t_9r`). Fall back to requiring every significant token
        # of the module id to appear as its own word in the asset name. Multi-app
        # upstreams stay strict: they must never pick a sibling artifact.
        tokens = module_tokens(module_id)
        token_sets = [tokens]
        # Some module IDs carry an author/suffix token that is absent from
        # asset names (e.g. lmk_controller_feerd -> LMK_Controller-v1.5.0.zip).
        # As a last resort, drop the final token when there are >= 3.
        if len(tokens) >= 3:
            token_sets.append(tokens[:-1])
        for tset in token_sets:
            if not tset:
                continue
            for asset in zips:
                name = asset["name"].lower()
                if all(
                    re.search(r"(?<![a-z0-9])" + re.escape(t) + r"(?![a-z0-9])", name)
                    for t in tset
                ):
                    scored.append((50, asset.get("updated_at", ""), asset))
            scored.sort(key=lambda t: (t[0], t[1]), reverse=True)
            if scored and scored[0][0] > 0:
                break
    if scored[0][0] <= 0 and not require_module_match and module_id == "gms-optimizer-reborn":
        # Legacy short naming used only by this module's 1.0.0 release.
        for asset in zips:
            name = asset["name"].lower()
            if re.match(r"^gms[_-]", name) and re.search(r"\d+\.\d+", name):
                s = 30
                if "debug" in name:
                    s -= 20
                scored.append((s, asset.get("updated_at", ""), asset))
        scored.sort(key=lambda t: (t[0], t[1]), reverse=True)
    if scored[0][0] <= 0:
        # No evidence this asset belongs to the module: never pick a sibling
        # app's artifact from a shared upstream release.
        return None
    return scored[0][2]


def github_multi_app(track: dict) -> bool:
    """Whether a track's upstream publishes several apps in one GitHub release."""
    return bool(((track.get("options") or {}).get("github") or {}).get("multi_app"))


VERSION_IN_NAME_RE = re.compile(r"(?:^|[_-])(v?\d+(?:\.\d+)+(?:-(?:beta|alpha|rc)\.[\w.]+)?)")
ZIP_EOCD_SIG = b"\x50\x4b\x05\x06"
ZIP_CEN_SIG = b"\x50\x4b\x01\x02"
ZIP_LOC_SIG = b"\x50\x4b\x03\x04"


def version_token_from_name(asset_name: str):
    """First semver-ish token in an asset name, e.g. `v9.35.54`."""
    m = VERSION_IN_NAME_RE.search(asset_name or "")
    return m.group(1) if m else None


def _probe_total(url: str):
    """Total byte size of url via a `bytes=0-0` range request."""
    req = Request(
        url, headers={"Range": "bytes=0-0", "User-Agent": USER_AGENT}
    )
    try:
        with urlopen(req, timeout=60) as resp:
            if resp.status != 206:
                return None
            content_range = resp.headers.get("Content-Range", "")
            if not content_range.startswith("bytes "):
                return None
            try:
                return int(content_range.split("/")[-1])
            except ValueError:
                return None
    except (HTTPError, URLError, OSError):
        return None


def _http_range(url: str, start: int, end: int):
    """Fetch bytes [start, end] (inclusive) of url."""
    req = Request(
        url,
        headers={"Range": f"bytes={start}-{end}", "User-Agent": USER_AGENT},
    )
    try:
        with urlopen(req, timeout=60) as resp:
            if resp.status != 206:
                return None
            data = resp.read()
            if len(data) < end - start + 1:
                return None
            return data
    except (HTTPError, URLError, OSError):
        return None


def read_module_prop_from_zip(zip_url: str):
    """Read `module.prop` from a remote release ZIP without downloading it.

    The ZIP is inspected through HTTP range requests: the end-of-central-
    directory record, then the central directory, then the local header and
    the deflated/stored bytes of the `module.prop` entry. Returns the file
    text, or None if it cannot be extracted.
    """
    total = _probe_total(zip_url)
    if total is None or total <= 0:
        return None
    tail = _http_range(zip_url, max(0, total - 131072), total - 1)
    if tail is None:
        return None
    data = tail
    idx = data.rfind(ZIP_EOCD_SIG)
    if idx < 0 or idx + 22 > len(data):
        return None
    cd_offset = struct.unpack("<I", data[idx + 16 : idx + 20])[0]
    cd_size = struct.unpack("<I", data[idx + 12 : idx + 16])[0]
    if cd_size <= 0 or cd_size > 8 * 1024 * 1024:
        return None

    cd = _http_range(zip_url, cd_offset, cd_offset + cd_size - 1)
    if cd is None:
        return None

    pos = 0
    while pos + 46 <= len(cd):
        if cd[pos : pos + 4] != ZIP_CEN_SIG:
            break
        method = struct.unpack("<H", cd[pos + 10 : pos + 12])[0]
        csize = struct.unpack("<I", cd[pos + 20 : pos + 24])[0]
        nlen = struct.unpack("<H", cd[pos + 28 : pos + 30])[0]
        elen = struct.unpack("<H", cd[pos + 30 : pos + 32])[0]
        clen = struct.unpack("<H", cd[pos + 32 : pos + 34])[0]
        loff = struct.unpack("<I", cd[pos + 42 : pos + 46])[0]
        name = cd[pos + 46 : pos + 46 + nlen].decode("utf-8", "replace")
        if name == "module.prop":
            lh = _http_range(zip_url, loff, loff + 29)
            if lh is None or len(lh) < 30:
                return None
            local_method = struct.unpack("<H", lh[8:10])[0]
            local_csize = struct.unpack("<I", lh[18:22])[0]
            local_nlen = struct.unpack("<H", lh[26:28])[0]
            local_elen = struct.unpack("<H", lh[28:30])[0]
            data_start = loff + 30 + local_nlen + local_elen
            raw = _http_range(zip_url, data_start, data_start + local_csize - 1)
            if raw is None:
                return None
            if method == 0 and local_method == 0:
                return raw.decode("utf-8", "replace")
            if method == 8 and local_method == 8:
                try:
                    return zlib.decompress(raw, -15).decode("utf-8", "replace")
                except zlib.error:
                    return None
            return None
        pos += 46 + nlen + elen + clen
    return None


def committed_update_json(root: Path, module_id: str):
    """The last committed update.json for a module, if any."""
    try:
        out = subprocess.check_output(
            ["git", "show", f"HEAD:modules/{module_id}/update.json"],
            text=True,
            cwd=str(root),
            stderr=subprocess.DEVNULL,
        )
        return json.loads(out)
    except Exception:
        return None


def fetch_latest_release(
    gh: str,
    repo: str,
    module_id: str,
    token: str,
    hint: str = "",
    require_module_match: bool = False,
):
    url = f"https://api.github.com/repos/{gh}/{repo}/releases?per_page=1"
    try:
        releases = api_get(url, token)
    except HTTPError as exc:
        print(f"  http error for {repo}: {exc.code}")
        return None
    except (URLError, OSError) as exc:
        print(f"  network error for {repo}: {exc}")
        return None
    if not releases:
        return None
    release_data = releases[0]
    asset = pick_asset(
        module_id,
        release_data.get("assets") or [],
        hint,
        require_module_match=require_module_match,
    )
    if asset is None:
        return None
    return {
        "zipUrl": asset["browser_download_url"],
        "size": asset.get("size", 0),
        "sha256": asset.get("digest") or "",
        "tag": release_data.get("tag_name") or "",
        "published_at": release_data.get("published_at") or "",
    }


def fetch_github_versions(
    gh: str,
    repo: str,
    module_id: str,
    token: str,
    hint: str = "",
    require_module_match: bool = False,
):
    """Return every installable release of a GitHub project, newest first.

    Mirrors `fetch_gitlab_versions` for GitHub: the full release history is
    rebuilt from the releases API so older builds stay installable, and each
    entry carries the upstream `prerelease` flag so apps can distinguish
    pre-releases from stable releases even when the version string has no
    alpha/beta/rc label (e.g. `OPCamera-v1.1.10`).
    """
    url = f"https://api.github.com/repos/{gh}/{repo}/releases?per_page=100"
    try:
        releases = api_get(url, token)
    except HTTPError as exc:
        print(f"  http error for {repo}: {exc.code}")
        return None
    except (URLError, OSError) as exc:
        print(f"  network error for {repo}: {exc}")
        return None

    versions = []
    for release in releases:
        tag = release.get("tag_name") or ""
        asset = pick_asset(
            module_id,
            release.get("assets") or [],
            hint,
            require_module_match=require_module_match,
        )
        if asset is None:
            continue
        versions.append(
            {
                "timestamp": parse_timestamp(
                    release.get("published_at") or release.get("created_at") or ""
                ),
                "version": tag,
                "versionCode": version_code_from_tag(tag),
                "zipUrl": asset["browser_download_url"],
                "changelog": release.get("body") or "",
                "size": asset.get("size", 0),
                "prerelease": bool(release.get("prerelease")),
            }
        )

    # Sort by release time first, see comment in fetch_gitlab_versions.
    versions.sort(key=lambda v: (v["timestamp"], v["versionCode"]), reverse=True)
    return versions


def patch_versions(versions):
    """Locate the newest version entry (MMRL reads `versions[0]`).

    MMRL treats the FIRST entry of `versions` as the current release, while
    mmrl-util writes histories oldest-first (newest last). Reorder newest-first
    and return the newest entry so the caller can fix its download URL.
    """
    if not versions:
        return None
    versions.sort(key=lambda v: v.get("versionCode", 0) or 0, reverse=True)
    return versions[0]


def commit_time(root):
    """Timestamp of `json/modules.json` in `HEAD`, if available."""
    try:
        out = subprocess.check_output(
            ["git", "show", "HEAD:json/modules.json"],
            text=True,
            cwd=str(root),
            stderr=subprocess.DEVNULL,
        )
        return json.loads(out).get("metadata", {}).get("timestamp")
    except Exception:
        return None


# Grounded metadata for modules whose mmrl-util ONLINE_JSON rebuild replaces
# the canonical index entry with a nested `metadata`/`track` shape and drops
# top-level license, categories, features and permissions. Licenses come from
# each upstream repository's LICENSE file; features/permissions from the
# release ZIP scripts and webroot contents.
ALLOWED_LICENSES = {
    "Apache-2.0", "GPL-2.0", "GPL-3.0", "AGPL-3.0", "LGPL-2.1",
    "LGPL-3.0", "MIT", "MPL-2.0", "BSD-2-Clause", "BSD-3-Clause",
    "ISC", "Unlicense", "CC0-1.0", "WTFPL", "Zlib",
    "Unknown", "Proprietary",
}

_PERM_MAP = (
    ("service", "magisk.permission.SERVICE"),
    ("post_fs_data", "magisk.permission.POST_FS_DATA"),
    ("sepolicy", "magisk.permission.SEPOLICY"),
    ("action", "magisk.permission.ACTION"),
    ("zygisk", "magisk.permission.ZYGISK"),
    ("webroot", "kernelsu.permission.WEBUI"),
)

CANONICAL_OVERRIDES = {
    "COPG-VD": {
        "license": "AGPL-3.0", "categories": ["Root Hide", "Magisk"],
        "support": "https://t.me/Priv8_VD",
        "features": {"service": True, "post_fs_data": True, "sepolicy": True, "zygisk": True, "webroot": True},
    },
    "vdbackup": {
        "license": "AGPL-3.0", "categories": ["Utilities", "Magisk", "KernelSU", "APatch"],
        "features": {"service": True, "post_fs_data": True, "sepolicy": True, "webroot": True},
    },
    "vddropbear": {
        "license": "Apache-2.0", "categories": ["Network", "Utilities", "Magisk", "KernelSU", "APatch"],
        "features": {"service": True, "action": True, "sepolicy": True, "webroot": True},
    },
    "vdinstaller": {
        "license": "AGPL-3.0", "categories": ["Utilities", "Magisk", "KernelSU", "APatch"],
        "features": {"service": True, "sepolicy": True, "webroot": True},
    },
    "vdgoogle": {
        "license": "AGPL-3.0", "categories": ["Utilities", "Magisk", "KernelSU"],
        "features": {"service": True, "webroot": True},
    },
    "deadhand": {
        "license": "MIT", "categories": ["Security", "Magisk", "KernelSU", "APatch"],
        "features": {"service": True, "post_fs_data": True, "action": True},
    },
    "AZenith": {
        "license": "Apache-2.0", "categories": ["Performance", "Magisk", "KernelSU"],
        "features": {"service": True, "post_fs_data": True, "action": True, "sepolicy": True},
    },
    "CRecordEvolution": {
        "license": "GPL-2.0", "categories": ["Utility", "Magisk", "KernelSU"],
        "features": {"service": True, "action": True, "webroot": True},
    },
    "magic_v2ray": {
        "license": "GPL-3.0", "categories": ["Network", "Magisk", "KernelSU"],
        "features": {"action": True},
    },
    "galaxy_watch_nfc_provide": {
        "license": "GPL-3.0", "categories": ["Utility", "KernelSU"],
        "features": {"service": True, "post_fs_data": True},
    },
    "fusehide": {
        "features": {"service": True, "post_fs_data": True, "sepolicy": True, "action": True},
        "permissions": [
            "magisk.permission.SERVICE", "magisk.permission.POST_FS_DATA",
            "magisk.permission.SEPOLICY", "magisk.permission.ACTION",
            "mmrl.permission.DEXS",
        ],
    },
}


def normalize_index_entries(index, modules_dir):
    """Restore canonical MMRL index fields after an mmrl-util ONLINE_JSON rebuild."""
    changed = False
    for mod in (index or {}).get("modules") or []:
        mid = mod.get("id")
        meta = mod.pop("metadata", None)
        track = mod.get("track") or {}
        bloated = isinstance(track, dict) and ("options" in track or "enable" in track)
        if meta is not None or bloated:
            changed = True
            meta = meta if isinstance(meta, dict) else {}
            for key in ("license", "homepage", "source", "support"):
                val = meta.get(key) or (track.get(key) if bloated else None)
                if val and key != "source" and mod.get(key) != val:
                    mod[key] = val
            for key in ("category", "categories", "maxApi", "minApi", "verified", "arch"):
                val = track.get(key) if bloated else None
                if val is not None and mod.get(key) != val:
                    mod[key] = val
            source = mod.get("homepage") or track.get("source") or track.get("update_to") or ""
            if source.endswith(".git"):
                source = source[:-4]
            mod["track"] = {
                "type": track.get("type") or "GIT",
                "added": int(track.get("added") or mod.get("added") or 1782357243),
                "source": source,
                "antifeatures": None,
                "build_metadata": f"https://zelect0r.github.io/zamr/modules/{mid}/track.json",
                "name": mid,
            }
        override = CANONICAL_OVERRIDES.get(mid) or {}
        # Propagate upstream GitHub repo moves from track.json into homepage,
        # track.source, support, and readme (only when those links still point
        # at the previous GitHub repository, preserving custom links like Telegram).
        track_file = Path(modules_dir) / str(mid) / "track.json"
        if track_file.is_file():
            try:
                disk_track = json.loads(track_file.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                disk_track = {}
            new_pair = (
                repo_pair(disk_track.get("source") or "")
                or repo_pair(disk_track.get("homepage") or "")
                or repo_pair(disk_track.get("update_to") or "")
            )
            old_pair = repo_pair(mod.get("homepage") or "")
            if new_pair and old_pair and (new_pair[0].lower(), new_pair[1].lower()) != (old_pair[0].lower(), old_pair[1].lower()):
                new_base = f"https://github.com/{new_pair[0]}/{new_pair[1]}"
                old_base = f"https://github.com/{old_pair[0]}/{old_pair[1]}"
                new_raw = f"https://raw.githubusercontent.com/{new_pair[0]}/{new_pair[1]}/"
                old_raw = f"https://raw.githubusercontent.com/{old_pair[0]}/{old_pair[1]}/"
                mod["homepage"] = new_base
                if isinstance(mod.get("track"), dict) and mod["track"].get("source", "").rstrip("/").lower() == old_base.lower():
                    mod["track"]["source"] = new_base
                sup = mod.get("support") or ""
                if sup.lower().startswith(old_base.lower()):
                    mod["support"] = new_base + sup[len(old_base):]
                rdm = mod.get("readme") or ""
                if rdm.lower().startswith(old_raw.lower()):
                    mod["readme"] = new_raw + rdm[len(old_raw):]
                changed = True
        features = override.get("features")
        features = override.get("features")
        if features:
            features = dict(features)
            permissions = override.get("permissions") or [
                perm for key, perm in _PERM_MAP if features.get(key)
            ]
            if mod.get("features") != features:
                mod["features"] = features
                changed = True
            if mod.get("permissions") != permissions:
                mod["permissions"] = permissions
                changed = True
        for key, value in override.items():
            if key in ("features", "permissions"):
                continue
            if key == "license" or mod.get(key) in (None, "", []):
                if mod.get(key) != value:
                    mod[key] = value
                    changed = True
        if (mod.get("license") or "").strip() not in ALLOWED_LICENSES:
            mod["license"] = "Unknown"
            changed = True
        cat = mod.get("categories")
        if isinstance(cat, list) and cat and not mod.get("category"):
            mod["category"] = cat[0]
            changed = True
        elif not mod.get("category"):
            mod["category"] = "Utility"
            changed = True
    return changed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()

    root = Path(args.root)
    modules_dir = root / "modules"

    if not modules_dir.is_dir():
        sys.exit(f"modules dir not found: {modules_dir}")

    token = os.getenv("GITHUB_TOKEN") or os.getenv("GITHUB_API_TOKEN") or ""
    changed = False

    index_file = root / "json" / "modules.json"
    index = load_json(index_file) if index_file.is_file() else None
    index_modules = {m.get("id"): m for m in (index or {}).get("modules", [])}

    for track_file in sorted(modules_dir.glob("*/track.json")):
        track = load_json(track_file)
        module_id = track.get("id")
        if not module_id or track.get("enable") is False:
            continue

        update_file = track_file.parent / "update.json"
        if not update_file.is_file():
            print(f"[{module_id}] no update.json, skipping")
            continue

        # Some upstreams moved off GitHub. For tracks that opt into
        # `options.gitlab.all_versions`, rebuild the complete release history
        # from the GitLab releases API so older builds stay installable.
        options = track.get("options") or {}
        gitlab_options = options.get("gitlab") or {}
        if gitlab_options.get("all_versions"):
            gitlab_pair = gitlab_repo_pair(
                track.get("source") or track.get("homepage") or track.get("update_to") or ""
            )
            if not gitlab_pair:
                print(f"[{module_id}] no GitLab repository configured, skipping")
                continue

            variant = gitlab_options.get("variant", "default")
            versions = fetch_gitlab_versions(*gitlab_pair, module_id, variant)
            if not versions:
                print(f"[{module_id}] no GitLab releases found, leaving as-is")
                continue

            if clamp_versions(versions, module_id):
                changed = True
            update_json = load_json(update_file)
            # A failed HEAD request yields size 0, keep the size we already
            # published for that release instead of churning the index.
            previous = {
                version.get("version"): version
                for version in (update_json.get("versions") or [])
            }
            for version in versions:
                old = previous.get(version["version"])
                if old and not version["size"]:
                    version["size"] = old.get("size", 0)
                if old and version["zipUrl"] == old.get("zipUrl") and not version["changelog"]:
                    version["changelog"] = old.get("changelog", "")

            latest = versions[0]
            if update_json.get("versions") != versions:
                changed = True
                update_json["versions"] = versions
                update_json["version"] = latest["version"]
                update_json["versionCode"] = latest["versionCode"]
                dump_json(update_file, update_json)
                print(f"[{module_id}] update.json  -> {len(versions)} releases")

            mod = index_modules.get(module_id)
            if mod is not None:
                name = gitlab_options.get("name")
                description = gitlab_options.get("description")
                if (
                    mod.get("versions") != versions
                    or mod.get("version") != latest["version"]
                    or mod.get("versionCode") != latest["versionCode"]
                    or mod.get("size") != latest["size"]
                    or (name is not None and mod.get("name") != name)
                    or (description is not None and mod.get("description") != description)
                ):
                    changed = True
                mod["versions"] = versions
                mod["version"] = latest["version"]
                mod["versionCode"] = latest["versionCode"]
                mod["size"] = latest["size"]
                if name is not None:
                    mod["name"] = name
                if description is not None:
                    mod["description"] = description
                print(f"[{module_id}] modules.json -> {len(versions)} releases")
            continue

        pair = repo_pair(track.get("update_to") or "")
        if not pair:
            print(f"[{module_id}] not a GitHub repo, skipping")
            continue

        owner, repo = pair
        # The previously published ZIP name is a good hint when upstream asset
        # names do not obviously match the module id (e.g. TrickyAddonModule).
        hint = ""
        prev = load_json(update_file)
        prev_versions = prev.get("versions") or []
        if prev_versions:
            prev_url = prev_versions[0].get("zipUrl") or ""
            hint = prev_url.rstrip("/").rsplit("/", 1)[-1]
            if hint.lower().endswith(".zip"):
                hint = hint[:-4]
        require_match = github_multi_app(track)
        all_versions = fetch_github_versions(
            owner,
            repo,
            module_id,
            token,
            hint,
            require_module_match=require_match,
        )
        # Be gentle with the unauthenticated rate limit (60 req/h).
        if not token:
            time.sleep(3)
        if not all_versions:
            # No asset that belongs to this module exists in the newest
            # release. If mmrl-util's sync pulled in a sibling app's artifact
            # from a shared upstream release (e.g. j-hc/revanced-magisk-module
            # publishing only Google Photos), restore the last committed
            # metadata so MMRL never offers a foreign app as an update for
            # this module.
            entry0 = prev_versions[0] if prev_versions else None
            if entry0 is not None:
                name0 = (
                    (entry0.get("zipUrl") or "").rstrip("/").rsplit("/", 1)[-1].lower()
                )
                if name0 and not any(k in name0 for k in module_keywords(module_id)):
                    committed = committed_update_json(root, module_id)
                    if committed is not None and committed.get("versions") != prev_versions:
                        changed = True
                        # Committed history may predate the publish-time sort
                        # and list versions newest-first by version code. Sort
                        # it by publish time so the restored index still
                        # satisfies the newest-first assertion.
                        committed_versions = sorted(
                            committed.get("versions", []),
                            key=lambda v: (
                                v.get("timestamp", 0),
                                v.get("versionCode", 0),
                            ),
                            reverse=True,
                        )
                        committed["versions"] = committed_versions
                        dump_json(update_file, committed)
                        print(
                            f"[{module_id}] restored prior metadata "
                            "(no matching asset in latest release)"
                        )
                        entry = patch_versions(committed_versions)
                        mod = index_modules.get(module_id)
                        if mod is not None and entry is not None:
                            mod["versions"] = committed_versions
                            mod["version"] = entry.get("version", mod.get("version"))
                            mod["versionCode"] = entry.get("versionCode", mod.get("versionCode"))
                            mod["size"] = entry.get("size", mod.get("size"))
                            print(f"[{module_id}] modules.json -> restored")
            continue

        entry = all_versions[0]
        url = entry["zipUrl"]
        size = entry["size"]

        update_json = load_json(update_file)
        local_changed = False
        # Preserve previously published changelog/sha256 for releases that are
        # re-discovered (the GitHub releases API does not carry our stored
        # fields). The version list itself is rebuilt from the full release
        # history so every published build stays visible.
        previous = {
            version.get("version"): version
            for version in (update_json.get("versions") or [])
        }
        # mmrl-util sync rewrites update.json without our stored fields, so
        # also preserve them from the committed index (json/modules.json).
        for version in (index_modules.get(module_id) or {}).get("versions") or []:
            previous.setdefault(version.get("version"), version)
        for version in all_versions:
            old = previous.get(version["version"])
            if old and old.get("changelog") and not version.get("changelog"):
                version["changelog"] = old["changelog"]
            if old and old.get("sha256") and not version.get("sha256"):
                version["sha256"] = old["sha256"]
            if old and old.get("timestamp") and not version.get("timestamp"):
                version["timestamp"] = old["timestamp"]
            if old and old.get("versionCode") is not None and version.get("versionCode") != old["versionCode"]:
                # Prefer previously published version codes: codes derived from
                # release tags are synthetic and often differ from the real
                # module.prop versionCode (e.g. v1.1.10 -> 1110 vs. 127).
                version["versionCode"] = old["versionCode"]
        if update_json.get("versions") != all_versions:
            local_changed = True

        # Verify the stored version label of the newest release against the
        # module's own module.prop. mmrl-util can parse the wrong ZIP when one
        # upstream release contains several apps (it may pick a sibling build),
        # and the label then describes another app entirely (e.g. YouTube's
        # version on the Music track). We only repair when the label does not
        # even reference the version in the asset name, so unrelated formatting
        # differences are left untouched.
        asset_name = url.rstrip("/").rsplit("/", 1)[-1]
        name_version = version_token_from_name(asset_name)
        stored_version = entry.get("version") or ""
        tag_code = version_code_from_tag(name_version or stored_version)
        name_mismatch = bool(
            name_version
            and name_version not in stored_version
            and name_version.lstrip("v") not in stored_version
        )
        code_looks_tag_derived = entry.get("versionCode") == tag_code
        if name_mismatch or code_looks_tag_derived:
            prop = read_module_prop_from_zip(url)
            if prop:
                prop_version = ""
                prop_code = None
                for line in prop.splitlines():
                    if line.startswith("version="):
                        prop_version = line.split("=", 1)[1].strip()
                    elif line.startswith("versionCode="):
                        try:
                            prop_code = int(line.split("=", 1)[1].strip())
                        except ValueError:
                            prop_code = None
                if name_mismatch and prop_version and prop_version != entry.get("version"):
                    local_changed = True
                    print(
                        f"[{module_id}] version {entry.get('version')!r} "
                        f"-> {prop_version!r}"
                    )
                    entry["version"] = prop_version
                if prop_code is not None and prop_code != entry.get("versionCode"):
                    local_changed = True
                    print(f"[{module_id}] versionCode {entry.get('versionCode')!r} -> {prop_code!r}")
                    entry["versionCode"] = prop_code
            elif name_mismatch:
                print(
                    f"  WARNING [{module_id}] could not read module.prop "
                    f"of {asset_name}"
                )

        # Corrections may have changed the version/versionCode of the newest
        # entry, so re-sort to keep the true newest release first (MMRL
        # installs `versions[0]`). Sort by release time first so preserved
        # real version codes cannot push newer releases below older ones.
        all_versions.sort(key=lambda v: (v["timestamp"], v["versionCode"]), reverse=True)
        entry = all_versions[0]
        url = entry["zipUrl"]
        size = entry["size"]
        if clamp_versions(all_versions, module_id):
            local_changed = True

        if local_changed:
            changed = True
            update_json["versions"] = all_versions
            update_json["version"] = entry.get("version", update_json.get("version"))
            update_json["versionCode"] = entry.get("versionCode", update_json.get("versionCode"))
            dump_json(update_file, update_json)
            print(
                f"[{module_id}] update.json  -> {url}"
                if entry.get("zipUrl") == url
                else f"[{module_id}] update.json  metadata fixed"
            )
        else:
            print(f"[{module_id}] update.json   unchanged")

        mod = index_modules.get(module_id)
        if mod is not None and entry is not None:
            # Mirror the full newest-first history from update.json so the
            # published index always exposes every release.
            new_versions = all_versions
            old_versions = mod.get("versions", [])
            meta_flip = (
                mod.get("version") != entry.get("version")
                or mod.get("versionCode") != entry.get("versionCode")
                or mod.get("size") != entry.get("size")
            )
            if meta_flip or old_versions != new_versions:
                changed = True
            mod["versions"] = new_versions
            mod["version"] = entry.get("version", mod.get("version"))
            mod["versionCode"] = entry.get("versionCode", mod.get("versionCode"))
            mod["size"] = entry.get("size", mod.get("size"))
            print(f"[{module_id}] modules.json -> {url}")

    # Backfill missing readme/support links from GitHub homepages so new modules
    # always get the detail-page links without manual editing.
    if index is not None:
        for mod in index.get("modules") or []:
            homepage = mod.get("homepage") or ""
            if not homepage.startswith("https://github.com/"):
                continue
            owner_repo = homepage[len("https://github.com/"):].strip("/")
            if "/" not in owner_repo:
                continue
            owner, repo = owner_repo.split("/", 1)
            if not mod.get("readme"):
                mod["readme"] = f"https://raw.githubusercontent.com/{owner}/{repo}/main/README.md"
                changed = True
            if not mod.get("support"):
                mod["support"] = f"{homepage.rstrip('/')}/issues"
                changed = True

    # mmrl-util's ONLINE_JSON rebuild emits nested metadata and drops canonical
    # top-level fields; restore them before publishing the index.
    if index is not None:
        if normalize_index_entries(index, modules_dir):
            changed = True

    # Mirror API-level and architecture metadata from each track.json into the
    # published index so the landing page can filter and display them.
    if index is not None:
        for mod in index.get("modules") or []:
            track_file = modules_dir / mod.get("id", "") / "track.json"
            if not track_file.is_file():
                continue
            track = load_json(track_file)
            for key in ("minApi", "maxApi", "arch"):
                val = track.get(key)
                if val is not None and mod.get(key) != val:
                    mod[key] = val
                    changed = True

    # Clamp versionCode values to MMRL's signed 32-bit range. Moshi fails the
    # entire feed when a single value overflows an Int, so every module and
    # version is sanitized here, regardless of which code path built it.
    clamped = False
    if index is not None:
        for mod in index.get("modules") or []:
            mid = mod.get("id", "")
            for v in mod.get("versions") or []:
                c = sanitize_version_code(v.get("versionCode"), mid, v.get("version"))
                if c is not None and c != v.get("versionCode"):
                    v["versionCode"] = c
                    clamped = True
            c = sanitize_version_code(mod.get("versionCode"), mid, mod.get("version"))
            if c is not None and c != mod.get("versionCode"):
                mod["versionCode"] = c
                clamped = True

    if index is not None:
        # Drop modules that no longer have a track directory (user-requested
        # removals) so they are not re-created on every run.
        track_ids = set()
        for tf in modules_dir.glob("*/track.json"):
            t = load_json(tf)
            if t.get("id") and t.get("enable") is not False:
                track_ids.add(t.get("id"))
        removed = [m.get("id") for m in index.get("modules", []) if m.get("id") not in track_ids]
        if removed:
            print("dropping modules without tracks:", removed)
            index["modules"] = [m for m in index.get("modules", []) if m.get("id") in track_ids]
            changed = True

        if changed or clamped:
            index["metadata"] = {"version": 1, "timestamp": time.time()}
        else:
            # Keep the previously published timestamp so no-op runs produce no
            # commit, otherwise every hourly run would re-commit and re-trigger.
            prev = commit_time(root)
            if prev is not None:
                index.setdefault("metadata", {})["timestamp"] = prev
        dump_json(index_file, index)
        print("modules.json metadata timestamp updated" if changed or clamped else "modules.json metadata timestamp preserved")

    print("done")


if __name__ == "__main__":
    main()
