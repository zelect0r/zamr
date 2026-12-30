#!/usr/bin/env python3
"""Capture the top section (hero through #about) of the landing page."""
import argparse
import functools
import http.server
import math
import socketserver
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

VIEWPORT_W = 1280
VIEWPORT_H = 1600
BOTTOM_PAD = 40
MIN_PNG_BYTES = 10_000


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


def capture(root: Path, output: Path, width: int = VIEWPORT_W) -> None:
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

            page.screenshot(
                path=str(output),
                clip={"x": 0, "y": 0, "width": width, "height": clip_h},
                animations="disabled",
            )
            browser.close()
    finally:
        httpd.shutdown()
        httpd.server_close()

    size = output.stat().st_size if output.exists() else 0
    if size < MIN_PNG_BYTES:
        raise RuntimeError(f"Captured screenshot looks too small ({size} bytes): {output}")
    print(f"wrote {output} ({width}x{clip_h}, {size} bytes)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--output", default=None)
    parser.add_argument("--width", type=int, default=VIEWPORT_W)
    args = parser.parse_args()
    root = Path(args.root).resolve()
    output = Path(args.output).resolve() if args.output else root / "assets/landing-preview-dark.png"
    capture(root, output, width=args.width)


if __name__ == "__main__":
    main()
