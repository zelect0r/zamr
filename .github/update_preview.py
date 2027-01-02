#!/usr/bin/env python3
"""Capture the top section (hero through #about) of the landing page."""
import argparse
import functools
import hashlib
import http.server
import math
import re
import socketserver
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

VIEWPORT_W = 1280
VIEWPORT_H = 1600
BOTTOM_PAD = 40
CROP_PAD = 3
MIN_CROP_W = 600
MIN_PNG_BYTES = 10_000
RAW_PREVIEW_URL = "https://raw.githubusercontent.com/zelect0r/zamr/main/assets/landing-preview-dark.png"


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_server(root: Path):
    handler = functools.partial(QuietHandler, directory=str(root))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, port


def capture(root: Path, output: Path, width: int = VIEWPORT_W, crop_pad: int = CROP_PAD) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    httpd, port = start_server(root)
    url = f"http://127.0.0.1:{port}/index.html"
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            context = browser.new_context(
                viewport={"width": width, "height": VIEWPORT_H},
                color_scheme="dark",
                reduced_motion="reduce",
                device_scale_factor=1,
            )
            context.add_init_script("localStorage.setItem('zamr-theme', 'dark');")
            page = context.new_page()
            page.goto(url, wait_until="networkidle", timeout=30_000)
            page.wait_for_selector("#stats .stat", timeout=15_000)
            page.wait_for_selector("#about", timeout=10_000)
            page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
            page.wait_for_timeout(300)

            box = page.locator("#about").bounding_box()
            if not box:
                raise RuntimeError("Could not measure #about bounding box")
            clip_h = min(math.ceil(box["y"] + box["height"] + BOTTOM_PAD), VIEWPORT_H)

            # Crop tightly to the horizontal bounds of the visible content
            # (the widest part is the centered hero/status pills area), so the
            # preview fills the README width without empty side margins.
            bounds = page.evaluate(
                """(limit) => {
                  const sels = ['.hero', '#stats', '#charts', '#about', '#latest', '#top-section', '.toolbar', 'table'];
                  let left = null, right = null;
                  for (const sel of sels) {
                    for (const el of document.querySelectorAll(sel)) {
                      const r = el.getBoundingClientRect();
                      if (r.width <= 0 || r.height <= 0 || r.top >= limit || r.bottom <= 0) continue;
                      if (left === null || r.left < left) left = r.left;
                      if (right === null || r.right > right) right = r.right;
                    }
                  }
                  return left === null ? null : { left, right };
                }""",
                clip_h,
            )
            crop_x = max(0, math.floor(bounds["left"] - crop_pad)) if bounds else 0
            crop_right = min(width, math.ceil(bounds["right"] + crop_pad)) if bounds else width
            crop_w = crop_right - crop_x
            if crop_w < MIN_CROP_W:
                crop_x, crop_w = 0, width
                crop_right = width
            overlay_right = width - crop_right + 24

            # Inject a clickable-hint pill overlay ONLY for the README preview
            # (GitHub README strips CSS positioning, so baking it into the PNG
            # keeps it reliable while leaving index.html untouched).
            page.evaluate(
                """(rightPx) => {
                  const el = document.createElement('div');
                  el.setAttribute('aria-hidden', 'true');
                  el.style.cssText = [
                    'position:fixed',
                    'top:18px',
                    'right:' + rightPx + 'px',
                    'z-index:9999',
                    'display:inline-flex',
                    'align-items:center',
                    'gap:14px',
                    'padding:18px 34px',
                    'border-radius:999px',
                    'background:linear-gradient(135deg,#6ea8ff 0%,#7df0c0 100%)',
                    'color:#04121c',
                    'font-family:"Inter",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif',
                    'font-size:27px',
                    'font-weight:800',
                    'letter-spacing:0.01em',
                    'line-height:1',
                    'box-shadow:0 14px 44px rgba(125,240,192,0.38),0 4px 16px rgba(0,0,0,0.42)',
                    'pointer-events:none'
                  ].join(';');
                  el.innerHTML =
                    'Click to open live page' +
                    '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" ' +
                    'stroke="currentColor" stroke-width="2.5" stroke-linecap="round" ' +
                    'stroke-linejoin="round" style="flex:none">' +
                    '<path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>' +
                    '<path d="M15 3h6v6"/>' +
                    '<path d="M10 14L21 3"/>' +
                    '</svg>';
                  document.body.appendChild(el);
                }""",
                overlay_right,
            )
            page.wait_for_timeout(100)

            page.screenshot(
                path=str(output),
                clip={"x": crop_x, "y": 0, "width": crop_w, "height": clip_h},
                animations="disabled",
            )
            browser.close()
    finally:
        httpd.shutdown()
        httpd.server_close()

    size = output.stat().st_size if output.exists() else 0
    if size < MIN_PNG_BYTES:
        raise RuntimeError(f"Captured screenshot looks too small ({size} bytes): {output}")
    digest = hashlib.sha256(output.read_bytes()).hexdigest()[:8]
    print(f"wrote {output} ({crop_w}x{clip_h}, crop x={crop_x}, {size} bytes, sha256={digest})")
    update_readme_cache_buster(root, digest)


def update_readme_cache_buster(root: Path, digest: str) -> None:
    readme = root / "README.md"
    if not readme.exists():
        return
    text = readme.read_text(encoding="utf-8")
    new_url = f"{RAW_PREVIEW_URL}?v={digest}"
    updated, count = re.subn(
        r'(?:https://raw\.githubusercontent\.com/zelect0r/zamr/main/)?assets/landing-preview-dark\.png(?:\?v=[0-9a-f]+)?',
        new_url,
        text,
        count=1,
    )
    if count and updated != text:
        readme.write_text(updated, encoding="utf-8")
        print(f"updated README.md preview URL -> {new_url}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--output", default=None)
    parser.add_argument("--width", type=int, default=VIEWPORT_W)
    parser.add_argument("--crop-pad", type=int, default=CROP_PAD)
    parser.add_argument(
        "--refresh-readme-only",
        action="store_true",
        help="Only refresh the ?v=<sha> cache-buster in README.md from the existing preview PNG.",
    )
    args = parser.parse_args()
    root = Path(args.root).resolve()
    output = Path(args.output).resolve() if args.output else root / "assets/landing-preview-dark.png"
    if args.refresh_readme_only:
        if not output.is_file():
            raise SystemExit(f"preview image not found: {output}")
        digest = hashlib.sha256(output.read_bytes()).hexdigest()[:8]
        update_readme_cache_buster(root, digest)
        return
    capture(root, output, width=args.width, crop_pad=args.crop_pad)


if __name__ == "__main__":
    main()
