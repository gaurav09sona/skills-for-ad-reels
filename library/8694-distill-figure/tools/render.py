#!/usr/bin/env python3
"""render.py — the visual feedback loop for Distill-style figures.

Loads a figure HTML in headless Chrome, screenshots it at several viewport widths,
and captures an interaction state (hovering the first [data-hover-demo] element),
so Claude can SEE the result and critique it against references/quality-checklist.md.

Why this exists: an LLM can't judge a figure it can't see. This closes the loop.

Usage:
    python3 render.py path/to/figure.html
    python3 render.py path/to/figure.html --root /skill/root --widths 380 720 1100
    python3 render.py path/to/figure.html --out shots/

Output: PNGs under <out>/<figure-stem>/  (default out = ./shots), and the paths
are printed at the end — Read those images to inspect/critique.

Requires: a `playwright` python install + Google Chrome (uses channel="chrome",
so no extra browser download). On this machine:
    python3 render.py figure.html
"""
import argparse
import http.server
import os
import socket
import socketserver
import sys
import threading
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sys.exit("playwright not found. Run with a python that has playwright installed, "
             "e.g. python3 render.py <figure.html>")

DEFAULT_WIDTHS = [380, 720, 1100]
HEIGHT = 900


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def serve(root: Path, port: int) -> socketserver.TCPServer:
    handler = lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=str(root), **k)
    httpd = socketserver.TCPServer(("127.0.0.1", port), handler)
    httpd.log_message = lambda *a, **k: None  # quiet
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("figure", help="path to the figure .html")
    ap.add_argument("--root", default=None,
                    help="web root to serve (default: the figure's parent dir)")
    ap.add_argument("--out", default=None, help="output dir (default: <tools>/shots)")
    ap.add_argument("--widths", nargs="*", type=int, default=DEFAULT_WIDTHS)
    ap.add_argument("--wait", type=int, default=700, help="ms to settle after load")
    ap.add_argument("--full", action="store_true",
                    help="screenshot the whole page (for multi-figure articles), "
                         "not just the first <figure>")
    ap.add_argument("--selector", default=None,
                    help="CSS selector of a single element to screenshot (e.g. a "
                         "specific figure inside a larger page). Overrides --full.")
    args = ap.parse_args()

    fig = Path(args.figure).resolve()
    if not fig.exists():
        sys.exit(f"no such figure: {fig}")
    root = Path(args.root).resolve() if args.root else fig.parent
    try:
        rel = fig.relative_to(root)
    except ValueError:
        sys.exit(f"figure {fig} is not inside root {root}; pass --root")

    out = Path(args.out).resolve() if args.out else (Path(__file__).parent / "shots")
    shot_dir = out / fig.stem
    shot_dir.mkdir(parents=True, exist_ok=True)

    port = free_port()
    httpd = serve(root, port)
    url = f"http://127.0.0.1:{port}/{rel.as_posix()}"
    saved, errors = [], []

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            for w in args.widths:
                page = browser.new_page(viewport={"width": w, "height": HEIGHT},
                                        device_scale_factor=2)
                page.on("console", lambda m: errors.append(f"[console.{m.type}] {m.text}")
                        if m.type in ("error", "warning") else None)
                page.on("pageerror", lambda e: errors.append(f"[pageerror] {e}"))
                page.goto(url, wait_until="networkidle")
                page.wait_for_timeout(args.wait)
                # crop to the figure when there is exactly one ("figure, body" in
                # document order always resolved to body, so figures were never cropped)
                def default_target():
                    figs = page.locator("figure")
                    return figs.first if figs.count() == 1 else page.locator("body")

                f = shot_dir / f"w{w}.png"
                if args.selector:
                    page.locator(args.selector).first.scroll_into_view_if_needed()
                    page.wait_for_timeout(200)
                    page.locator(args.selector).first.screenshot(path=str(f))
                elif args.full:
                    page.screenshot(path=str(f), full_page=True)
                else:
                    default_target().screenshot(path=str(f))
                saved.append(f)

                # interaction state: hover the first demo element at the widest pass
                if w == max(args.widths):
                    demo = page.locator("[data-hover-demo]").first
                    if demo.count() > 0:
                        demo.hover()
                        page.wait_for_timeout(250)
                        f2 = shot_dir / f"w{w}-hover.png"
                        default_target().screenshot(path=str(f2))
                        saved.append(f2)
                page.close()
            browser.close()
    finally:
        httpd.shutdown()

    print("\n=== screenshots ===")
    for s in saved:
        print(s)
    uniq = sorted(set(e for e in errors if e))
    if uniq:
        print("\n=== page console errors/warnings ===")
        for e in uniq:
            print(e)
    else:
        print("\nno console errors.")
    print(f"\nRead the PNGs above, then critique against references/quality-checklist.md.")


if __name__ == "__main__":
    main()
