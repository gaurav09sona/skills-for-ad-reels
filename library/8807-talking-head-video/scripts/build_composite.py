#!/usr/bin/env python3
"""
Master composite for a talking-head explainer video.

Reads a segments.json describing which knowledge-graphic clip covers which time
window, and produces the final video:
  base = full-frame talking head (source) + its original audio
  during each knowledge window: the graphic clip is overlaid full-frame, and the
    circular avatar is overlaid top-left
  subtitles are burned over everything

Why this design: keeping the original source as the spine means audio stays in
perfect sync and the "full face" segments need no extra work — we only *overlay*
graphics + shrink-to-avatar during the knowledge windows. The graphic clips are
ProRes 4444 with an alpha fade at their edges, so they crossfade onto the face.

segments.json:
{
  "source": "source.mp4",
  "avatar": "avatar.mov",
  "avatar_pos": "40:120",
  "subtitles": "subs.ass",
  "output": "final.mp4",
  "crf": 19,
  "segments": [
    {"clip": "clips/RecruitChart.mov", "start": 13.27, "end": 40.25},
    {"clip": "clips/ThesisKeys.mov",   "start": 40.41, "end": 55.71}
  ]
}

Usage:
  build_composite.py segments.json            # build filter.txt and run ffmpeg
  build_composite.py segments.json --dry-run  # just write filter.txt and print the cmd
"""
import json, sys, subprocess, shlex

def main():
    cfg_path = sys.argv[1]
    dry = "--dry-run" in sys.argv
    cfg = json.load(open(cfg_path))

    source   = cfg["source"]
    avatar   = cfg.get("avatar")
    avapos   = cfg.get("avatar_pos", "40:120")
    subs     = cfg.get("subtitles")
    out      = cfg.get("output", "final.mp4")
    crf      = cfg.get("crf", 19)
    segs     = cfg["segments"]

    # input order: 0=source, 1=avatar (if any), then one per clip
    inputs = [source]
    if avatar:
        inputs.append(avatar)
    clip_base = len(inputs)
    for s in segs:
        inputs.append(s["clip"])

    lines = []
    # time-shift each clip so frame 0 lands at its window start
    for i, s in enumerate(segs):
        idx = clip_base + i
        lines.append(f"[{idx}:v]setpts=PTS+{s['start']}/TB[g{i}];")
    # chain graphic overlays onto the base
    cur = "[0:v]"
    for i, s in enumerate(segs):
        nxt = f"[b{i}]"
        lines.append(f"{cur}[g{i}]overlay=0:0:enable='between(t,{s['start']},{s['end']})'{nxt};")
        cur = nxt
    # avatar overlay during the union of all windows
    if avatar:
        union = "+".join(f"between(t,{s['start']},{s['end']})" for s in segs)
        ax, ay = avapos.split(":")
        lines.append(f"{cur}[1:v]overlay={ax}:{ay}:enable='{union}'[bav];")
        cur = "[bav]"
    # burn subtitles last
    if subs:
        lines.append(f"{cur}ass={subs}[vout]")
        vmap = "[vout]"
    else:
        # rename last label to vout
        lines[-1] = lines[-1].rstrip(";")
        vmap = cur

    filter_txt = "\n".join(lines)
    open("filter.txt", "w").write(filter_txt + "\n")

    cmd = ["ffmpeg", "-hide_banner", "-stats", "-loglevel", "error"]
    for inp in inputs:
        cmd += ["-i", inp]
    cmd += ["-filter_complex_script", "filter.txt",
            "-map", vmap, "-map", "0:a",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", str(crf), "-preset", "medium",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out, "-y"]

    print("=== filter.txt ===")
    print(filter_txt)
    print("\n=== ffmpeg ===")
    print(" ".join(shlex.quote(c) for c in cmd))
    if dry:
        return
    subprocess.run(cmd, check=True)
    print(f"\nWROTE {out}")

if __name__ == "__main__":
    main()
