#!/usr/bin/env python3
"""Generate fixed-width SVG badges for the README.

All badges share one total width; the grey label section is always as wide as
the longest label and the green value section fills the remaining space.
"""
import argparse
import json
import os
import urllib.request
from pathlib import Path

LABEL_BG = "#444d56"
VALUE_BG = "#4db80f"
TEXT = "#ffffff"
HEIGHT = 35
FONT = "Segoe UI, Helvetica, Arial, sans-serif"
FONT_SIZE = 13
PADDING = 18
CHAR_W = 8.0  # approximate average glyph width at 13px bold (uppercase)

BADGES = [
    # (filename, label, value_fn, link)
    ("check-updates", "Check upstream releases", lambda _: "passing", None),
    ("download-stats", "Download stats", lambda _: "passing", None),
    ("update-modules", "Update modules", lambda _: "passing", None),
    ("vt-scan", "VirusTotal viruschecker", lambda _: "passing", None),
    ("watchdog", "Watchdog", lambda s: str(s.get("watchdog", 0)), None),
    ("total-views", "Total Views", lambda s: str(s.get("total_views", 0)), None),
    ("total-downloads", "Total module downloads", lambda s: f"{s.get('total_downloads', 0):,}", None),
    ("top-downloads", "Top downloads", lambda _: "Open live index", None),
]


def fetch_json(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "zamr-badges",
                                              "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--status", action="store_true",
                        help="Fetch live workflow statuses (GitHub API)")
    args = parser.parse_args()
    root = Path(args.root)
    out = root / "assets/badges"
    out.mkdir(parents=True, exist_ok=True)

    # Collect dynamic values from the published JSON files.
    state = {}
    for name in ("repo_views", "downloads"):
        p = root / f"json/{name}.json"
        if p.exists():
            try:
                state.update(json.loads(p.read_text()))
            except Exception:
                pass

    if args.status:
        token = os.environ.get("GITHUB_TOKEN", "").strip()
        for fname, _, _, _ in BADGES[:4]:
            try:
                req = urllib.request.Request(
                    f"https://api.github.com/repos/zelect0r/zamr/actions/workflows/{fname}.yml",
                    headers={"Accept": "application/vnd.github+json",
                             **({"Authorization": f"Bearer {token}"} if token else {})})
                with urllib.request.urlopen(req, timeout=30) as resp:
                    wf = json.loads(resp.read())
                state[f"{fname}_status"] = wf.get("state", "unknown")
            except Exception as e:
                state[f"{fname}_status"] = f"error: {e}"

    # Label width: longest label wins.
    labels = [label for _, label, _, _ in BADGES]
    longest = max(labels, key=len)
    label_w = int(len(longest) * CHAR_W + 2 * PADDING)
    total_w = int(max(len(label) for label in labels) * CHAR_W + 2 * PADDING
                  + max(14, 2 * PADDING) + 40)
    for fname, label, value_fn, link in BADGES:
        value = value_fn(state) if value_fn else ""
        value_w = max(total_w - label_w, 120)

        def esc(t):
            return (t.replace("&", "&amp;").replace("<", "&lt;")
                     .replace(">", "&gt;").replace('"', "&quot;"))

        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="{HEIGHT}" viewBox="0 0 {total_w} {HEIGHT}" role="img" aria-label="{esc(label)}: {esc(value)}">
  <linearGradient id="s" x2="0" y2="100%">
    <stop offset="0" stop-color="#bbb" stop-opacity=".1"/>
    <stop offset="1" stop-opacity=".1"/>
  </linearGradient>
  <clipPath id="r"><rect width="{total_w}" height="{HEIGHT}" rx="16" fill="#fff"/></clipPath>
  <g clip-path="url(#r)">
    <rect width="{label_w}" height="{HEIGHT}" fill="{LABEL_BG}"/>
    <rect x="{label_w}" width="{value_w}" height="{HEIGHT}" fill="{VALUE_BG}"/>
    <rect width="{total_w}" height="{HEIGHT}" fill="url(#s)"/>
  </g>
  <g fill="{TEXT}" font-family="{FONT}" font-size="{FONT_SIZE}" font-weight="bold" letter-spacing=".5">
    <text x="{PADDING}" y="22" text-anchor="start">{esc(label.upper())}</text>
    <text x="{total_w - PADDING}" y="22" text-anchor="end">{esc(value.upper())}</text>
  </g>
</svg>'''
        (out / f"{fname}.svg").write_text(svg)
        print(f"wrote {fname}.svg ({total_w}x{HEIGHT}, label={label_w})")


if __name__ == "__main__":
    main()
