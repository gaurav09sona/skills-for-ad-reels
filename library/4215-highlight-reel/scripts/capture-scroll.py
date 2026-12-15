#!/usr/bin/env python3
"""Scripted-scroll capture of a scroll/WebGL site to a raw video (highlight-reel skill).

Records a HEADED Chromium session: load, dwell, then many small scroll steps to the
bottom. Small steps matter: Lenis/ScrollTrigger-scrub sites interpolate toward the
scroll target, so one instant jump snaps or skips the animation entirely.

Output: newest .webm inside --outdir (Playwright names files randomly).
Next step: scripts/encode-loop.sh -i <recording> -o <site>/assets/shots/<name> -T 10
(the motion is at the END of the recording, so trim from the tail, never the head).

Requires: pip install playwright && playwright install chromium
"""
import argparse
import pathlib
import sys


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("url", help="URL verified in Phase 0 (live site or locally served dist)")
    ap.add_argument("--outdir", default="/tmp/looprec", help="where the raw recording lands")
    ap.add_argument("--steps", type=int, default=95,
                    help="scroll steps; ~95 x 110ms = ~10.5s of motion")
    ap.add_argument("--step-ms", type=int, default=110, help="ms between scroll steps")
    ap.add_argument("--dwell", type=float, default=3.0,
                    help="seconds to let the hero/WebGL settle before scrolling")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=960,
                    help="record larger than the 720w output so encode downsamples")
    ap.add_argument("--lenis", action="store_true",
                    help="drive window.lenis.scrollTo (sites that hijack native scroll)")
    args = ap.parse_args()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("playwright missing: pip install playwright && playwright install chromium")

    with sync_playwright() as p:
        # WebGL renders BLACK in headless (no GPU). Headed uses the real macOS GPU.
        browser = p.chromium.launch(headless=False, args=[
            "--ignore-gpu-blocklist", "--enable-webgl",
            "--use-gl=angle", "--enable-gpu-rasterization"])
        ctx = browser.new_context(
            viewport={"width": args.width, "height": args.height},
            record_video_dir=args.outdir,
            record_video_size={"width": args.width, "height": args.height})
        page = ctx.new_page()
        try:
            # WebGL sites hold sockets open, so networkidle NEVER fires and goto
            # times out. Expected and harmless: the recording is already rolling.
            page.goto(args.url, wait_until="networkidle", timeout=25000)
        except Exception:
            pass
        page.wait_for_timeout(int(args.dwell * 1000))

        total = page.evaluate(
            "document.documentElement.scrollHeight - window.innerHeight")
        if not total:
            print("WARN: page reports no scrollable height; recording will be static. "
                  "Pinned-canvas site? Check the body actually scrolls, or use wheel "
                  "events (see references/capture-playwright.md).", file=sys.stderr)
            total = 0

        for i in range(1, args.steps + 1):
            y = int(total * i / args.steps)
            if args.lenis:
                page.evaluate(f"window.lenis && window.lenis.scrollTo({y})")
            else:
                page.evaluate(f"window.scrollTo(0, {y})")
            page.wait_for_timeout(args.step_ms)

        page.wait_for_timeout(800)  # let the final section settle on camera
        ctx.close()  # REQUIRED: closing the context is what flushes the video file
        browser.close()

    vids = sorted(pathlib.Path(args.outdir).glob("**/*.webm"),
                  key=lambda f: f.stat().st_mtime)
    if not vids:
        sys.exit(f"no recording found in {args.outdir}")
    print(f"raw recording: {vids[-1]}")
    print("next: scripts/encode-loop.sh -i", vids[-1],
          "-o <site>/assets/shots/<name> -T 10")


if __name__ == "__main__":
    main()
