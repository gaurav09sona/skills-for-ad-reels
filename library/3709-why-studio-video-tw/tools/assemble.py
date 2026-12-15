#!/usr/bin/env python3
"""Cut the generated clips to the voiceover and export the final 16:9 MP4.

Usage: python3 assemble.py PROJECT_DIR [--res 1080] [--font PATH]

Reads  PROJECT_DIR/plan/timing.json     (from align.py)
       PROJECT_DIR/plan/clips.json      (optional "overlay": {"text": "3 CLUES", "pos": "top"|"center"|"bottom"})
       PROJECT_DIR/clips/clipNN.mp4     (NN = clip id, two digits)
       PROJECT_DIR/audio/voiceover.*
Writes PROJECT_DIR/final/<slug>.mp4

Each clip is trimmed to its narration. If the narration is longer than the clip, the clip is slowed (up to 1.25x)
and its last frame is held. The clips' own sound is dropped; only the voiceover plays. Missing clips become a grey
placeholder card so the cut still renders, and are listed at the end.
"""
import argparse, glob, json, os, shutil, subprocess, sys, tempfile

FONT_GUESSES = ["PatrickHand-Regular.ttf", "Patrick Hand", "Comic Neue:bold", "DejaVu Sans:bold", "sans:bold"]


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def probe_duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    return float(out) if out else 0.0


def find_font(explicit, here):
    if explicit:
        return explicit
    local = glob.glob(os.path.join(here, "fonts", "*.ttf"))
    if local:
        return local[0]
    if shutil.which("fc-match"):
        for g in FONT_GUESSES[1:]:
            p = subprocess.run(["fc-match", "-f", "%{file}", g], capture_output=True, text=True).stdout.strip()
            if p and os.path.exists(p):
                return p
    return None


def esc(text):
    return text.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--res", type=int, default=1080, choices=[720, 1080, 1440, 2160])
    ap.add_argument("--font")
    a = ap.parse_args()
    P = a.project
    H = a.res
    W = H * 16 // 9
    here = os.path.dirname(os.path.abspath(__file__))

    timing = json.load(open(os.path.join(P, "plan", "timing.json")))
    plan = {c["id"]: c for c in json.load(open(os.path.join(P, "plan", "clips.json")))["clips"]}
    vo = sorted(glob.glob(os.path.join(P, "audio", "voiceover.*")))
    if not vo:
        sys.exit("no audio/voiceover.* found")
    font = find_font(a.font, here)

    tmp = tempfile.mkdtemp(prefix="why-assemble-")
    parts, missing, held = [], [], []
    base = f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=white,setsar=1,fps=30"
    for c in timing["clips"]:
        cid, L = c["id"], max(0.5, c["end"] - c["start"])
        src = os.path.join(P, "clips", f"clip{cid:02d}.mp4")
        part = os.path.join(tmp, f"p{cid:03d}.mp4")
        vf = []
        if os.path.exists(src):
            D = probe_duration(src) or 8.0
            if L <= D:
                vf.append(f"trim=0:{L:.3f},setpts=PTS-STARTPTS")
            else:
                f = min(L / D, 1.25)
                vf.append(f"setpts={f:.4f}*PTS")
                rest = L - D * f
                if rest > 0.01:
                    vf.append(f"tpad=stop_mode=clone:stop_duration={rest:.3f}")
                    held.append(cid)
            vf.append(base)
            inp = ["-i", src]
        else:
            missing.append(cid)
            inp = ["-f", "lavfi", "-i", f"color=c=0xEDEDED:s={W}x{H}:r=30:d={L:.3f}"]
            if font:
                vf.append(f"drawtext=fontfile='{font}':text='CLIP {cid:02d} MISSING':fontsize={H // 12}:"
                          f"fontcolor=0x2B2F55:x=(w-tw)/2:y=(h-th)/2")
            vf.append("setsar=1,fps=30")
        ov = plan.get(cid, {}).get("overlay")
        if ov and ov.get("text") and font:
            y = {"top": "h*0.10", "center": "(h-th)/2", "bottom": "h*0.80"}.get(ov.get("pos", "bottom"), "h*0.80")
            vf.append(f"drawtext=fontfile='{font}':text='{esc(ov['text'])}':fontsize={H // 10}:fontcolor=white:"
                      f"borderw={max(2, H // 180)}:bordercolor=black:x=(w-tw)/2:y={y}")
        vf.append(f"trim=0:{L:.3f},format=yuv420p")
        run(["ffmpeg", "-y", *inp, "-an", "-vf", ",".join(vf), "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "18", "-r", "30", part])
        parts.append(part)

    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as fh:
        fh.writelines(f"file '{p}'\n" for p in parts)
    silent = os.path.join(tmp, "video.mp4")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent])

    total = probe_duration(silent)
    os.makedirs(os.path.join(P, "final"), exist_ok=True)
    slug = os.path.basename(os.path.abspath(P))
    out = os.path.join(P, "final", f"{slug}.mp4")
    fade_at = max(0.0, total - 1.0)
    run(["ffmpeg", "-y", "-i", silent, "-i", vo[0],
         "-filter_complex",
         f"[0:v]fade=t=out:st={fade_at:.2f}:d=1[v];"
         f"[1:a]loudnorm=I=-14:TP=-1.5:LRA=7,apad,atrim=0:{total:.3f},afade=t=out:st={fade_at:.2f}:d=1[a]",
         "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out])
    shutil.rmtree(tmp, ignore_errors=True)

    print(f"final: {out} ({total:.1f}s, {W}x{H}, 30fps)")
    if held:
        print("held last frame (narration longer than clip): " + ", ".join(f"{i:02d}" for i in held))
    if missing:
        print("MISSING clips (grey placeholder used): " + ", ".join(f"{i:02d}" for i in missing))
    if not font:
        print("note: no font found, overlays and placeholder labels were skipped")


if __name__ == "__main__":
    main()
