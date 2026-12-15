#!/usr/bin/env python3
"""Record an explainer to MP4, GIF, or a lightweight looping web preview clip.

For explainer-kit pages the page is opened with ?record=1: every step plays in order, steps with a
demo() perform their scripted taps (a ripple marks each tap), the Back/Next/Replay buttons are hidden
and the step dots stay visible. Other pages are recorded for --seconds, optionally clicking a Next
button every --click-next seconds.

usage: python record.py PAGE.html [--out OUT_BASENAME] [--width 380] [--scale 2] [--fps 30]
                        [--gif-fps 12] [--gif-width 480] [--seconds 60] [--click-next 0] [--no-gif]
                        [--preview] [--stage-only] [--crf 20] [--thumb PATH.jpg]

--preview records a lightweight 16:10 looping MP4 of the drawing stage (760x474, 15 fps, ~100-300 KB)
for gallery cards and hero mosaics, with no GIF.
Needs ffmpeg on PATH.
"""
import argparse
import base64
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from browser import launch  # noqa: E402
for _s in (sys.stdout, sys.stderr):   # report lines contain arrows and quotes; a Windows console or pipe may not take them
    try: _s.reconfigure(errors='replace')
    except AttributeError: pass

NEXT_JS = r"""() => { const re = /^(next|continue|›|»|→|>)\b|\bnext\b/i;
  const b = [...document.querySelectorAll('button, [role=button]')].find(e => re.test((e.getAttribute('aria-label') || '') + ' ' + (e.textContent || '').trim()) && e.offsetParent !== null);
  if (b) b.click(); return !!b; }"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("page")
    ap.add_argument("--out", default=None)
    ap.add_argument("--width", type=int, default=380, help="CSS width of the viewport")
    ap.add_argument("--scale", type=float, default=2)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--crf", type=int, default=20, help="x264 quality (higher = smaller file)")
    ap.add_argument("--gif-fps", type=int, default=12)
    ap.add_argument("--gif-width", type=int, default=480)
    ap.add_argument("--seconds", type=float, default=240, help="hard limit")
    ap.add_argument("--click-next", type=float, default=0, help="non-kit pages: click Next every N seconds")
    ap.add_argument("--no-gif", action="store_true")
    ap.add_argument("--gif-max-mb", type=float, default=9.5, help="shrink the GIF until it is under this size")
    ap.add_argument("--stage-only", action="store_true", help="crop to the drawing stage padded to 16:10 (no caption/controls)")
    ap.add_argument("--preview", action="store_true", help="preset for lightweight 760x474 looping web preview MP4")
    ap.add_argument("--thumb", default=None, help="also save a crisp 760x475 JPEG thumbnail from the settled mid-preview frame")
    a = ap.parse_args()
    if a.preview:
        a.stage_only = True
        a.no_gif = True
        if a.width == 380:
            a.width = 560
        if a.scale == 2:
            a.scale = 1.5
        if a.fps == 30:
            a.fps = 15
        if a.crf == 20:
            a.crf = 27
        if a.seconds == 240:
            a.seconds = 11
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found on PATH")
    page_path = pathlib.Path(a.page).resolve()
    out = pathlib.Path(a.out) if a.out else page_path.with_suffix("")
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="kxrec_"))
    frames = []
    bg_hex = "#1E2023"
    with sync_playwright() as pw:
        br = launch(pw)
        # Screencast frames arrive at CSS-pixel size, so render at scale by zooming the page instead.
        ctx = br.new_context(viewport={"width": int(a.width * a.scale), "height": 2200}, device_scale_factor=1)
        page = ctx.new_page()
        page.add_init_script(f"document.addEventListener('DOMContentLoaded', () => document.documentElement.style.zoom = '{a.scale}')")
        page.goto(page_path.as_uri() + "?record=1")
        page.wait_for_load_state("networkidle", timeout=15000)
        kit = page.evaluate("() => !!window.EXPLAINER")
        if kit:
            page.evaluate("() => window.EXPLAINER.ready")
            bg_hex = page.evaluate("() => (window.K && window.K.C && window.K.C.bg) || '#1E2023'")
        sel = "svg.kx-stage" if (kit and a.stage_only) else None
        if sel:
            page.evaluate("() => { const e = document.querySelector('svg.kx-stage'); if (e) e.setAttribute('data-kx-rec', ''); }")
        else:
            page.evaluate("() => { const e = (window.EXPLAINER && window.EXPLAINER.root) || document.body; e.setAttribute('data-kx-rec', ''); }")
        box = page.locator("[data-kx-rec]").bounding_box()      # viewport pixels, zoom included
        vh = int(box["y"] + box["height"] + 28)
        page.set_viewport_size({"width": int(a.width * a.scale), "height": max(vh, 300)})
        box = page.locator("[data-kx-rec]").bounding_box()
        box = {"x": box["x"], "y": box["y"], "w": box["width"], "h": box["height"]}
        cdp = ctx.new_cdp_session(page)

        def on_frame(ev):
            frames.append((ev["metadata"]["timestamp"], ev["data"]))
            try:
                cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]})
            except Exception:
                pass

        cdp.on("Page.screencastFrame", on_frame)
        cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92, "everyNthFrame": 1,
                                          "maxWidth": int(a.width * a.scale), "maxHeight": max(vh, 300)})
        t0 = time.time()
        last_click = t0
        while time.time() - t0 < a.seconds:
            page.wait_for_timeout(200)
            if kit and page.evaluate("() => !!window.EXPLAINER.done"):
                page.wait_for_timeout(800)
                break
            if not kit and a.click_next and time.time() - last_click > a.click_next:
                last_click = time.time()
                if not page.evaluate(NEXT_JS):
                    break
        cdp.send("Page.stopScreencast")
        br.close()
    if len(frames) < 2:
        sys.exit("no frames captured")
    frames.sort()
    lines = []
    for k, (ts, data) in enumerate(frames):
        p = tmp / f"f{k:05d}.jpg"
        p.write_bytes(base64.b64decode(data))
        dur = (frames[k + 1][0] - ts) if k + 1 < len(frames) else 0.8
        lines += [f"file '{p.as_posix()}'", f"duration {max(dur, 0.001):.4f}"]
    lines.append(f"file '{(tmp / f'f{len(frames) - 1:05d}.jpg').as_posix()}'")
    (tmp / "list.txt").write_text("\n".join(lines), encoding="utf-8")
    from PIL import Image
    with Image.open(tmp / "f00000.jpg") as im0:
        fw, fh = im0.size
        s = fw / int(a.width * a.scale)   # frame pixels per viewport pixel (1 unless the browser downscaled)
    pad = int(12 * s) if a.stage_only else 0
    cx = max(0, int(box["x"] * s - pad)) // 2 * 2
    cy = max(0, int(box["y"] * s - pad)) // 2 * 2
    cw = min(int(box["w"] * s + pad * 2), fw - cx) // 2 * 2
    ch = min(int(box["h"] * s + pad * 2), fh - cy) // 2 * 2
    crop = f"crop={cw}:{ch}:{cx}:{cy}"
    if a.stage_only:
        # Fit cleanly inside 760x474 (16:10, even dimensions) padded with the explainer's own background
        bg_ff = bg_hex.lstrip("#")
        vf_mp4 = (f"{crop},scale=760:474:force_original_aspect_ratio=decrease:flags=lanczos,"
                  f"pad=760:474:(ow-iw)/2:(oh-ih)/2:color=0x{bg_ff},fps={a.fps},format=yuv420p")
    else:
        vf_mp4 = f"{crop},fps={a.fps},format=yuv420p"
    mp4 = out.with_suffix(".mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(tmp / "list.txt"),
                    "-vf", vf_mp4, "-c:v", "libx264", "-crf", str(a.crf), "-preset", "slow",
                    "-an", "-movflags", "+faststart", str(mp4)], check=True)
    print(f"wrote {mp4} ({mp4.stat().st_size / 1e3:.0f} KB)")
    if a.thumb:
        th = pathlib.Path(a.thumb)
        th.parent.mkdir(parents=True, exist_ok=True)
        # Grab a settled frame ~30% into the clip (after initial draw-in finishes)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{min(2.8, a.seconds * 0.3):.2f}",
                        "-i", str(mp4), "-frames:v", "1", "-q:v", "3", str(th)], check=True)
        print(f"wrote {th} ({th.stat().st_size / 1e3:.0f} KB)")
    if not a.no_gif:
        gif = out.with_suffix(".gif")
        vf = (f"fps={a.gif_fps},scale={a.gif_width}:-1:flags=lanczos,split[x][y];"
              f"[x]palettegen=max_colors=96:stats_mode=diff[p];[y][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp4), "-vf", vf, str(gif)], check=True)
        # LinkedIn and most chat apps choke on GIFs over ~10 MB: step down frame rate and width until it fits
        for fps, width in ((10, a.gif_width), (8, int(a.gif_width * .85)), (6, int(a.gif_width * .75))):
            if gif.stat().st_size <= a.gif_max_mb * 1e6:
                break
            vf = (f"fps={fps},scale={width}:-1:flags=lanczos,split[x][y];"
                  f"[x]palettegen=max_colors=64:stats_mode=diff[p];[y][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp4), "-vf", vf, str(gif)], check=True)
        print(f"wrote {gif} ({gif.stat().st_size / 1e6:.1f} MB)" + ("" if gif.stat().st_size <= a.gif_max_mb * 1e6 else " - still large; record single steps with ?step=N"))
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
