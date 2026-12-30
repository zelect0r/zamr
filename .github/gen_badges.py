#!/usr/bin/env python3
"""Generate fixed-width SVG badges for the README (with GitHub logo)."""
import argparse
import base64
import html
import json
import os
import urllib.request
from pathlib import Path

# Palette matching the landing page (index.html dark theme)
LABEL_BG = "#0d1730"
VALUE_GRAD_START = "#6ea8ff"
VALUE_GRAD_END = "#7df0c0"
DANGER_BG = "#ff8fa3"
BORDER = "#243456"
LABEL_TEXT = "#eef3ff"
VALUE_TEXT = "#04121c"
HEIGHT = 28
RADIUS = 13.5
FONT = "Segoe UI, Helvetica, Arial, sans-serif"
FONT_SIZE = 11
PADDING = 14
CHAR_W = 8.5
LOGO_W = 14
LOGO_GAP = 6
VALUE_MIN_W = 140

# GitHub Octicons "mark-github" (16x16 viewBox)
GH_LOGO = (
    "M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 "
    "0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13"
    "-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66"
    ".07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15"
    "-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 "
    "1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56"
    ".82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07"
    "-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8"
    "-8-8z"
)

BADGES = [
    ("check-updates", "Check upstream releases", "passing"),
    ("download-stats", "Download stats", "passing"),
    ("update-modules", "Update modules", "passing"),
    ("vt-scan", "VirusTotal viruschecker", "passing"),
    ("watchdog", "Watchdog Issues", "state"),
    ("total-views", "Total Views", "total_views"),
    ("total-downloads", "Total module downloads", "total_downloads"),
    ("top-downloads", "Top downloads", "Open live index"),
    ("modules", "Modules", "modules"),
    ("modules-with-downloads", "Modules with downloads", "modules_with_downloads"),
    ("vt-clean", "VirusTotal clean", "vt_clean"),
    ("vt-pending", "VirusTotal pending", "vt_pending"),
    ("vt-flagged", "VirusTotal flagged", "vt_flagged"),
    ("module-overview", "Module Overview", "Open Live Page"),
    ("module-index", "Module Index", "JSON"),
    ("vt-results", "VirusTotal Results", "JSON"),
    ("changelog", "Changelog", "Open"),
    ("rss-feed", "RSS Feed", "Feed"),
    ("weekly-digests", "Weekly Digests", "Open"),
    ("contributors", "Contributors", "Open"),
    ("open-issues", "Open Issues", "Open"),
    ("source-code", "Source Code", "Open"),
    ("kofi-badge", "Support zelect0r/zamr", "Ko-fi"),
]

# VirusTotal badges use the white VirusTotal shield logo.
VT_BADGES = {"vt-scan", "vt-clean", "vt-pending", "vt-flagged", "vt-results"}
# Fresh filenames invalidate GitHub's aggressive README image cache.
OUT_NAMES = {
    "vt-scan": "virustotal-scan",
    "vt-clean": "virustotal-clean",
    "vt-pending": "virustotal-pending",
    "vt-flagged": "virustotal-flagged",
    "vt-results": "virustotal-results",
}

# Dedicated white icons (16x16, stroke-style like Octicons) for non-GitHub
# badges. Badges that represent GitHub Actions, Issues, Contributors or the
# repository itself intentionally keep the GitHub mark.
CUSTOM_ICONS = {
    "download-stats": "M8 2v8m0 0l-3-3m3 3l3-3M2.5 13.5h11",
    "update-modules": (
        "M13 7a5 5 0 0 0-8.7-3.2L3 5m0-3v3h3"
        "M3 9a5 5 0 0 0 8.7 3.2L13 11m0 3v-3h-3"
    ),
    "total-views": (
        "M1.5 8s2.6-4.5 6.5-4.5S14.5 8 14.5 8 11.9 12.5 8 12.5 1.5 8 1.5 8z"
        "M8 9.7a1.7 1.7 0 1 0 0-3.4 1.7 1.7 0 0 0 0 3.4z"
    ),
    "total-downloads": "M8 2v8m0 0l-3-3m3 3l3-3M2.5 13.5h11",
    "top-downloads": (
        "M5 2.5h6v4a3 3 0 0 1-6 0v-4z"
        "M5 3.5H3v1.5A2.5 2.5 0 0 0 5.5 7.5"
        "M11 3.5h2v1.5A2.5 2.5 0 0 1 10.5 7.5"
        "M8 9.5v2.5M5.5 13h5"
    ),
    "modules": "M8 1.5l6 3.2v6.6L8 14.5l-6-3.2V4.7L8 1.5zM2 4.7l6 3.2 6-3.2M8 7.9v6.6",
    "modules-with-downloads": (
        "M8 1.5l6 3.2v6.6L8 14.5l-6-3.2V4.7L8 1.5zM2 4.7l6 3.2 6-3.2"
        "M8 8.7v3m0 0l-1.3-1.3M8 11.7l1.3-1.3"
    ),
    "module-overview": "M2 2.5h5v5H2zM9 2.5h5v5H9zM2 9h5v5H2zM9 9h5v5H9z",
    "module-index": (
        "M4 1.5h5l3 3v10H4zM9 1.5v3h3"
        "M6.5 8.5L5 10l1.5 1.5M9.5 8.5L11 10l-1.5 1.5"
    ),
    "changelog": "M3 8a5 5 0 1 0 1.4-3.5M3 3v2.5h2.5M8 5v3.3l2.2 1.3",
    "rss-feed": "M2.6 7.4a6 6 0 0 1 6 6M2.6 3.4a10 10 0 0 1 10 10M3.4 12.6h.01",
    "weekly-digests": (
        "M2.5 4h11v9.5h-11zM5 2.5v3M11 2.5v3M2.5 7h11"
        "M5 9.5h2M5 11.5h4"
    ),
}


COFFEE_LOGO = (
    "M17 8h1a4 4 0 1 1 0 8h-1"
    "M3 8h14v9a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4V8z"
    "M6 2v2M10 2v2M14 2v2"
)

def esc(s):
    return html.escape(str(s), quote=True)


def fetch_workflow_status(fname, token):
    url = (
        "https://api.github.com/repos/zelect0r/zamr/actions/workflows/"
        f"{fname}.yml"
    )
    req = urllib.request.Request(url)
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.loads(r.read())
        return data.get("state", "unknown")
    except Exception:
        return "passing"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--status", action="store_true", help="Fetch live workflow status")
    args = parser.parse_args()
    root = Path(args.root)

    state = {}
    for name in ("json/repo_views.json", "json/downloads.json"):
        p = root / name
        if p.exists():
            try:
                state.update(json.loads(p.read_text()))
            except Exception:
                pass
    if args.status:
        token = os.environ.get("GITHUB_TOKEN", "").strip()
        for fname, _, _ in BADGES[:4]:
            state[f"{fname}_status"] = fetch_workflow_status(fname, token)

    # Derived module statistics (modules count, count with downloads, VT stats)
    try:
        mod_index = json.loads((root / "json/modules.json").read_text())
        state["modules"] = len(mod_index.get("modules", []))
    except Exception:
        state["modules"] = 0
    state["modules_with_downloads"] = sum(
        1 for v in state.get("downloads", {}).values() if v
    )
    try:
        vt_payload = json.loads((root / "json/vt.json").read_text())
        results = vt_payload.get("results", {})
        clean = sum(1 for r in results.values() if isinstance(r, dict) and r.get("status") == "clean")
        flagged = sum(1 for r in results.values() if isinstance(r, dict) and r.get("status") == "flagged")
        pending = sum(1 for r in results.values() if isinstance(r, dict) and r.get("status") == "pending")
        total = len(results)
    except Exception:
        clean, flagged, pending, total = 0, 0, 0, 0
    state["vt_clean"] = f"{clean}/{total}"
    state["vt_pending"] = pending
    state["vt_flagged"] = flagged

    longest = max(len(label) for _, label, _ in BADGES)
    label_w = int(longest * CHAR_W + 2 * PADDING + LOGO_W + LOGO_GAP)
    total_w = label_w + VALUE_MIN_W
    value_w = total_w - label_w
    logo_y = (HEIGHT - LOGO_W) // 2
    text_y = logo_y + LOGO_W // 2 + round(FONT_SIZE * 0.35)  # = 18 → visual text center matches icon center (14)

    out_dir = root / "assets/badges/white"
    out_dir.mkdir(parents=True, exist_ok=True)
    vt_png = root / "assets/badges/vt-logo-white.png"
    vt_logo_uri = (
        "data:image/png;base64," + base64.b64encode(vt_png.read_bytes()).decode("ascii")
        if vt_png.exists() else ""
    )

    for fname, label, key in BADGES:
        if key == "state":
            value = state.get("watchdog", 0)
        elif key in ("total_views", "total_downloads", "modules", "modules_with_downloads", "vt_clean", "vt_pending", "vt_flagged"):
            value = state.get(key, 0)
        else:
            value = key

        if isinstance(value, int):
            value_text = f"{int(value):,}".replace(",", ".")
            if key == "total_downloads":
                pass
        else:
            value_text = str(value)
        logo_d = COFFEE_LOGO if "kofi" in fname else GH_LOGO
        vb = "0 0 24 24" if "kofi" in fname else "0 0 16 16"
        label_upper = label.upper()
        value_upper = value_text.upper()

        # The module-overview and top-downloads badges link out to the live
        # pages: add a small external-link arrow (↗) and shift the value text
        # left of it.
        EXTL_W = 12
        EXTL_GAP = 6
        value_x = total_w - PADDING
        ext_icon = ""
        if fname in ("module-overview", "top-downloads"):
            value_x = total_w - PADDING - EXTL_W - EXTL_GAP
            ext_icon = f'''  <svg x="{total_w - PADDING - EXTL_W}" y="{logo_y + 1}" width="{EXTL_W}" height="{EXTL_W}" viewBox="0 0 24 24" fill="none" stroke="{VALUE_TEXT}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
    <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6M15 3h6v6M10 14L21 3"/>
  </svg>
'''

        # Same left padding as every other badge; on the Ko-fi badge align the
        # rendered ink center of the cup (body dominates over the thin steam)
        # with the rendered ink center of the label text (y=13.83).
        logo_x = PADDING
        label_x = PADDING + LOGO_W + LOGO_GAP
        icon_y = 5.6 if "kofi" in fname else logo_y

        if fname in VT_BADGES and vt_logo_uri:
            logo_markup = (
                f'  <image x="{logo_x}" y="{icon_y}" width="{LOGO_W}" '
                f'height="{LOGO_W}" href="{vt_logo_uri}" aria-hidden="true"/>\n'
            )
        elif fname in CUSTOM_ICONS:
            logo_markup = (
                f'  <svg x="{logo_x}" y="{icon_y}" width="{LOGO_W}" height="{LOGO_W}" '
                f'viewBox="0 0 16 16" fill="none" stroke="{LABEL_TEXT}" stroke-width="1.5" '
                f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">\n'
                f'    <path d="{CUSTOM_ICONS[fname]}"/>\n'
                f'  </svg>\n'
            )
        elif "kofi" in fname:
            logo_markup = (
                f'  <svg x="{logo_x}" y="{logo_y}" width="{LOGO_W}" height="{LOGO_W}" '
                f'viewBox="{vb}" fill="none" stroke="{LABEL_TEXT}" stroke-width="2.1" '
                f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">\n'
                f'    <path d="{logo_d}"/>\n'
                f'  </svg>\n'
            )
        else:
            logo_markup = (
                f'  <svg x="{logo_x}" y="{icon_y}" width="{LOGO_W}" height="{LOGO_W}" '
                f'viewBox="{vb}" aria-hidden="true">\n'
                f'    <path fill="{LABEL_TEXT}" d="{logo_d}"/>\n'
                f'  </svg>\n'
            )

        is_flagged = key == "vt_flagged" and isinstance(value, (int, float)) and value > 0
        value_fill = DANGER_BG if is_flagged else "url(#val)"

        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="{HEIGHT}" viewBox="0 0 {total_w} {HEIGHT}" role="img" aria-label="{esc(label)}: {esc(value_text)}">
  <defs>
    <linearGradient id="val" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{VALUE_GRAD_START}"/>
      <stop offset="1" stop-color="{VALUE_GRAD_END}"/>
    </linearGradient>
    <clipPath id="r"><rect x="0.5" y="0.5" width="{total_w - 1}" height="{HEIGHT - 1}" rx="{RADIUS}"/></clipPath>
  </defs>
  <g clip-path="url(#r)">
    <rect width="{label_w}" height="{HEIGHT}" fill="{LABEL_BG}"/>
    <rect x="{label_w}" width="{value_w}" height="{HEIGHT}" fill="{value_fill}"/>
  </g>
  <rect x="0.5" y="0.5" width="{total_w - 1}" height="{HEIGHT - 1}" rx="{RADIUS}" fill="none" stroke="{BORDER}" stroke-width="1"/>
{logo_markup}  <g font-family="{FONT}" font-size="{FONT_SIZE}" font-weight="bold" letter-spacing=".5">
    <text x="{label_x}" y="{text_y}" fill="{LABEL_TEXT}" text-anchor="start">{esc(label_upper)}</text>
    <text x="{value_x}" y="{text_y}" fill="{VALUE_TEXT}" text-anchor="end">{esc(value_upper)}</text>
  </g>
{ext_icon}</svg>
'''
        out_name = OUT_NAMES.get(fname, fname)
        target = out_dir / f"{out_name}.svg"
        target.write_text(svg)
        print(f"wrote {out_name}.svg ({total_w}x{HEIGHT}, label={label_w})")


if __name__ == "__main__":
    main()
