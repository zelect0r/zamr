#!/usr/bin/env python3
"""Generate an RSS 2.0 feed for the published module releases."""
import argparse
import datetime
import json
import html
from pathlib import Path

BASE_URL = "https://zelect0r.github.io/zamr/"


def esc(text):
    return html.escape(str(text), quote=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    root = Path(args.root)

    index = json.loads((root / "json/modules.json").read_text())
    modules = index.get("modules", [])

    now = datetime.datetime.now(datetime.timezone.utc)
    entries = []
    for m in modules:
        r = (m.get("versions") or [{}])[0]
        ts = r.get("timestamp") or 0
        entries.append((ts, m, r))
    entries.sort(key=lambda item: item[0], reverse=True)

    items = []
    for ts, m, r in entries:
        title = f"{m.get('name') or m['id']} {r.get('version') or ''}".strip()
        link = r.get("zipUrl") or (m.get("homepage") or "")
        desc = m.get("description") or ""
        if ts:
            pub = datetime.datetime.fromtimestamp(ts, datetime.timezone.utc)
        else:
            pub = now
        items.append(
            f"    <item>\n"
            f"      <title>{esc(title)}</title>\n"
            f"      <link>{esc(link)}</link>\n"
            f"      <description>{esc(desc)}</description>\n"
            f"      <guid isPermaLink=\"false\">{esc(m['id'])}-{esc(r.get('version') or '')}</guid>\n"
            f"      <pubDate>{pub.strftime('%a, %d %b %Y %H:%M:%S %z')}</pubDate>\n"
            f"    </item>\n"
        )

    feed = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n'
        "  <channel>\n"
        f"    <title>{esc(index.get('name') or 'zelect0r Android Modules Repository')}</title>\n"
        f"    <link>{esc(BASE_URL)}</link>\n"
        f"    <description>{esc(index.get('description') or 'Live index of Android root modules for Magisk, KernelSU, APatch and MMRL.')}</description>\n"
        f"    <atom:link href=\"{esc(BASE_URL)}feed.xml\" rel=\"self\" type=\"application/rss+xml\"/>\n"
        f"    <lastBuildDate>{now.strftime('%a, %d %b %Y %H:%M:%S %z')}</lastBuildDate>\n"
        + "".join(items)
        + "  </channel>\n"
        + "</rss>\n"
    )

    out = root / "feed.xml"
    out.write_text(feed)
    print(f"wrote {out} with {len(items)} items")


if __name__ == "__main__":
    main()
