"""Frame-perfect MP4 export: seek the timeline frame by frame, screenshot, pipe to ffmpeg.

    kit/mo render <name>
    kit/mo render <name> --fps 30 --from intro --to 12
    kit/mo render <name> --format vertical
    kit/mo still <name> idea+=1.5

Opens index.html?render, waits for window.motion.ready, then for each frame i
calls motion.seek(i / fps). Each scene's voice clip is muxed in at its offset.
--scene idea renders only that scene (the page is built with just it).
"""
import argparse, subprocess, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright


def automation(keys, offset):
    """music(level, at, ramp) keys -> an ffmpeg volume expression in the stream's own time
    (film time = t + offset). Same ramps as musicLevel() in motion.js."""
    pts, lv = [(0.0, 1.0)], 1.0
    for k in keys:
        pts.append((k["t"], lv))
        lv = k["level"]
        pts.append((k["t"] + k["ramp"], lv))
    T = f"(t+{offset:.3f})"
    expr = f"{pts[-1][1]:.4f}"
    for (t0, v0), (t1, v1) in reversed(list(zip(pts, pts[1:]))):
        seg = f"{v0:.4f}" if t1 - t0 < 1e-6 else f"({v0:.4f}+({v1 - v0:.4f})*({T}-{t0:.3f})/{t1 - t0:.3f})"
        expr = f"if(lt({T},{t1:.3f}),{seg},{expr})"
    return expr.replace(",", "\\,")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", type=Path, help="project dir (or a .html file)")
    ap.add_argument("-o", "--out", type=Path, help="output path (default <project>/out/video[-format].mp4)")
    ap.add_argument("--fps", type=int, help="frames per second (default: the page's, usually 60)")
    ap.add_argument("--format", default="landscape", help="landscape | vertical | square")
    ap.add_argument("--from", dest="start", default="0", help="start time or label")
    ap.add_argument("--to", dest="end", help="end time or label (default: end)")
    ap.add_argument("--scale", type=float, default=1, help="device scale factor, e.g. 2 for 4K from a 1080p stage")
    ap.add_argument("--scene", help="only these scenes, comma separated")
    ap.add_argument("--cc", action="store_true", help="burn in subtitles")
    ap.add_argument("--remux", action="store_true", help="rebuild only the audio onto the existing video (no frame capture)")
    ap.add_argument("--stems", action="store_true", help="also write each audio track (voice, music, sfx) as a .wav next to the video")
    ap.add_argument("--still", help="save one PNG at this time/label instead of a video")
    ap.add_argument("--check", action="store_true", help="contact sheet: every storyboard frame -> out/check.png")
    ap.add_argument("--crf", type=int, default=18)
    ap.add_argument("--no-audio", action="store_true")
    a = ap.parse_args()

    page_path = a.project if a.project.suffix == ".html" else a.project / "index.html"
    proj = page_path.parent
    suffix = ("" if a.format == "landscape" else f"-{a.format}") + (f"-{a.scene.replace(',', '+')}" if a.scene else "")
    out_dir = proj / "out"
    out_dir.mkdir(exist_ok=True)
    url = page_path.resolve().as_uri() + f"?render&format={a.format}" + (f"&scene={a.scene}" if a.scene else "") + ("&cc" if a.cc else "")

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(device_scale_factor=a.scale)
        # A project without a voiceover yet has no out/voice.js; that 404 is expected.
        page.on("console", lambda m: m.type in ("error", "warning") and "Failed to load resource" not in m.text
                and print(f"[page {m.type}] {m.text}"))
        page.on("pageerror", lambda e: print(f"[page error] {e}"))
        page.goto(url)
        page.wait_for_function("window.motion && window.motion.ready", timeout=30000)
        info = page.evaluate("({fps: motion.fps, size: motion.size, duration: motion.duration, audio: motion.audio})")
        w, h = info["size"]
        page.set_viewport_size({"width": w, "height": h})
        fps = a.fps or info["fps"]
        t_of = lambda x: page.evaluate("x => Motion.timeOf(x)", x)
        t0 = t_of(a.start)
        t1 = t_of(a.end) if a.end else info["duration"]

        if a.check:
            # The same frames as the Storyboard tab: each stretch of narration, settled.
            shots = [(f"{x['scene']}.{x['i']}", round(x["t"], 3)) for x in page.evaluate("motion.shots")]
            tmp = out_dir / "check"
            tmp.mkdir(exist_ok=True)
            for old in tmp.glob("*.png"):
                old.unlink()
            for i, (k, t) in enumerate(shots):
                page.evaluate("t => motion.seek(t)", t)
                page.screenshot(path=str(tmp / f"{i:02d}-{k}.png"))
                print(f"  {k:>20}  {t:6.2f}s")
            cols = 3 if len(shots) > 4 else 2
            rows = -(-len(shots) // cols)
            sheet = a.out or out_dir / f"check{suffix}.png"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-pattern_type", "glob", "-i", str(tmp / "*.png"),
                            "-vf", f"scale={w // 2}:-1,pad=iw+8:ih+8:4:4:color=0x0e0e10,tile={cols}x{rows}",
                            "-frames:v", "1", str(sheet)], check=True)
            print(f"wrote {sheet} ({len(shots)} frames; individual ones in {tmp})")
            return

        if a.still:
            out = a.out or out_dir / f"still-{a.still.replace('+=', '+').replace('-=', '-')}{suffix}.png"
            page.evaluate("t => motion.seek(t)", t_of(a.still))
            page.screenshot(path=str(out))
            print(f"wrote {out}")
            return

        out = a.out or out_dir / f"video{suffix}.mp4"
        n = max(1, round((t1 - t0) * fps))
        if a.remux:
            if not out.exists():
                sys.exit(f"--remux needs an existing {out}")
            silent = out.with_name(out.stem + ".video-only.mp4")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(out), "-map", "0:v", "-c", "copy", str(silent)], check=True)
            cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent)]
        else:
            cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps), "-c:v", "png", "-i", "-"]
        clips = [] if a.no_audio else [c for c in info["audio"] if c["at"] + c["duration"] > t0 and c["at"] < t1]
        music = info.get("music") or {"duck": 0.4, "fade": 3}
        dur = n / fps
        filters, groups = [], {"voice": [], "music": [], "sfx": []}
        for k, c in enumerate(clips, start=1):
            src = c["src"].removeprefix("file://").split("?")[0]
            skip = max(0.0, t0 - c["at"])  # render starts mid-clip
            cmd += (["-ss", f"{skip:.3f}"] if skip else []) + ["-t", f"{c['duration'] - skip:.3f}", "-i", src]
            delay = max(0, round((c["at"] - t0) * 1000))
            chain = f"[{k}:a]aresample=48000,volume={c.get('vol', 1):.3f}"
            if c.get("kind") == "music" and c.get("keys"):
                chain += f",volume='{automation(c['keys'], skip)}':eval=frame"
            if c.get("kind") == "music":
                end = c["duration"] - skip
                chain += f",afade=t=in:d=1.5,afade=t=out:st={max(0, end - music['fade']):.3f}:d={music['fade']}"
            filters.append(f"{chain},adelay={delay}:all=1[a{k}]")
            groups[c.get("kind", "voice")].append(f"[a{k}]")
        mixed = lambda ins, out: filters.append(
            f"{''.join(ins)}amix=inputs={len(ins)}:normalize=0:duration=longest[{out}]" if len(ins) > 1 else f"{ins[0]}anull[{out}]")
        tracks = {}  # kind -> its current filter label
        for kind, ins in groups.items():
            if ins:
                mixed(ins, f"{kind}0"); tracks[kind] = f"{kind}0"
        if "music" in tracks and "voice" in tracks:
            # Duck the music under the narration (the player does the same with a volume ramp).
            # pad the key so the compressor doesn't stop the music when the narration ends
            filters.append("[voice0]asplit=2[voice1][vkey0]")
            filters.append("[vkey0]apad[vkey]")
            ratio = 1 / max(music["duck"], 0.05)
            filters.append(f"[music0][vkey]sidechaincompress=threshold=0.02:ratio={ratio:.1f}:attack=60:release=600[music1]")
            tracks.update(voice="voice1", music="music1")
        if a.stems:
            # One file per track next to the video: video-voice.wav, video-music.wav, video-sfx.wav.
            for k, lab in list(tracks.items()):
                filters.append(f"[{lab}]asplit=2[{k}_mix][{k}_stem]"); tracks[k] = f"{k}_mix"
        if tracks:
            mixed([f"[{lab}]" for lab in tracks.values()], "aout")
            cmd += ["-filter_complex", ";".join(filters), "-map", "0:v", "-map", "[aout]",
                    "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.3f}"]
        # Stem outputs go after the video output, so they don't pick up its options.
        stems = [x for k in (tracks if a.stems else [])
                 for x in ("-map", f"[{k}_stem]", "-t", f"{dur:.3f}", str(out.with_name(f"{out.stem}-{k}.wav")))]
        vcodec = ["-c:v", "copy"] if a.remux else ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", str(a.crf), "-preset", "medium"]
        cmd += vcodec + ["-movflags", "+faststart", str(out)] + stems
        if a.remux:
            subprocess.run(cmd, check=True)
            silent.unlink()
            browser.close()
            print(f"remuxed audio onto {out}")
            return
        ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)

        started = time.time()
        for i in range(n):
            page.evaluate("t => motion.seek(t)", t0 + i / fps)
            ff.stdin.write(page.screenshot(type="png"))
            if i % fps == 0 or i == n - 1:
                el = time.time() - started
                eta = el / (i + 1) * (n - i - 1)
                sys.stdout.write(f"\rframe {i + 1}/{n}  {el:5.1f}s elapsed  ~{eta:5.1f}s left ")
                sys.stdout.flush()
        ff.stdin.close()
        code = ff.wait()
        browser.close()
        print()
        if code:
            sys.exit(f"ffmpeg exited with {code}")
        print(f"wrote {out}  ({n} frames, {n / fps:.2f}s @ {fps}fps, {w * a.scale:g}×{h * a.scale:g})")


if __name__ == "__main__":
    main()
