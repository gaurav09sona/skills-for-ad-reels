#!/usr/bin/env python3
"""
hud.py - find the static overlay (game HUD: hotbar, hearts, ammo; recorder watermark; facecam frame) of a gameplay
clip, so a 9:16 reframe can keep it whole as a steady band or crop it out (event key "hud" in a job).
Standard library + ffmpeg: samples small greyscale frames across the clip and keeps pixels that never change
but carry detail (a black sky never changes either - it has no edges).

  python hud.py clip.mp4                       # region per screen zone, as fractions [x, y, w, h]
  python hud.py clip.mp4 --preview hud.png     # + a frame with the detected boxes drawn
  python hud.py clip.mp4 --start 20 --length 30 --samples 40

Use the "bottom" region as {"hud": {"mode": "keep" | "drop", "region": [x, y, w, h]}} on the 9:16 events.
Check the preview: menus, open inventories or a static camera make everything look like HUD.
"""
import argparse
import json
import subprocess
import sys

SW, SH = 192, 108


def frames(path, start, length, n):
    dur = length
    if not dur:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                           capture_output=True, text=True)
        dur = max(1.0, float(r.stdout.strip() or 10) - start)
    fps = n / dur
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(dur), "-i", path, "-vf",
                          "fps=%f,scale=%d:%d:flags=area,format=gray" % (fps, SW, SH), "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    size = SW * SH
    return [raw[i * size:(i + 1) * size] for i in range(len(raw) // size)]


def detect(fr, std_max=6.0, edge_min=10.0):
    n = len(fr)
    if n < 4:
        raise SystemExit("not enough frames decoded")
    size = SW * SH
    mean = [0.0] * size
    for f in fr:
        for i in range(size):
            mean[i] += f[i]
    mean = [m / n for m in mean]
    var = [0.0] * size
    for f in fr:
        for i in range(size):
            d = f[i] - mean[i]
            var[i] += d * d
    static = [False] * size
    for y in range(1, SH - 1):
        for x in range(1, SW - 1):
            i = y * SW + x
            if var[i] / n > std_max * std_max:
                continue
            g = abs(mean[i + 1] - mean[i - 1]) + abs(mean[i + SW] - mean[i - SW])
            static[i] = g > edge_min
    return static


def boxes(static):
    """static pixels per zone -> bounding boxes (fractions), ignoring isolated pixels"""
    zones = {"bottom": (0.0, 0.62, 1.0, 1.0), "top": (0.0, 0.0, 1.0, 0.25), "left": (0.0, 0.2, 0.3, 0.8),
             "right": (0.7, 0.2, 1.0, 0.8)}
    out = {}
    for name, (x0, y0, x1, y1) in zones.items():
        xs, ys = [], []
        for y in range(int(y0 * SH), int(y1 * SH)):
            for x in range(int(x0 * SW), int(x1 * SW)):
                i = y * SW + x
                if static[i] and sum(1 for d in (-1, 1, -SW, SW) if 0 <= i + d < SW * SH and static[i + d]) >= 2:
                    xs.append(x); ys.append(y)
        if len(xs) >= 25:
            xs.sort(); ys.sort()
            k = max(1, len(xs) // 50)     # trim 2 % outliers on each side
            bx0, bx1, by0, by1 = xs[k], xs[-k - 1], ys[k], ys[-k - 1]
            pad = 2
            out[name] = [round(max(0, bx0 - pad) / SW, 3), round(max(0, by0 - pad) / SH, 3),
                         round(min(SW, bx1 - bx0 + 1 + 2 * pad) / SW, 3), round(min(SH, by1 - by0 + 1 + 2 * pad) / SH, 3)]
            out[name][3] = round(min(1 - out[name][1], out[name][3]), 3)
            out[name + "_pixels"] = len(xs)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clip")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--length", type=float, default=0.0)
    ap.add_argument("--samples", type=int, default=32)
    ap.add_argument("--preview", help="PNG with the boxes drawn on a middle frame")
    a = ap.parse_args(argv)
    st = detect(frames(a.clip, a.start, a.length, a.samples))
    res = boxes(st)
    print(json.dumps(res, indent=1))
    if "bottom" in res:
        b = res["bottom"]
        print('\n9:16 event: "hud": {"mode": "keep", "region": [%s, %s, %s, %s]}   (or "mode": "drop")' % tuple(b))
    else:
        print("\nno static region at the bottom: nothing to keep or drop")
    if a.preview:
        dr = []
        for name in ("bottom", "top", "left", "right"):
            if name in res:
                x, y, w, h = res[name]
                dr.append("drawbox=x=iw*%s:y=ih*%s:w=iw*%s:h=ih*%s:color=yellow:t=4" % (x, y, w, h))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a.start + max(0.5, (a.length or 4) / 2)), "-i", a.clip,
                        "-frames:v", "1", "-vf", ",".join(dr + ["scale=960:-2"]) if dr else "scale=960:-2", a.preview], check=False)
        print("preview:", a.preview)
    return 0


if __name__ == "__main__":
    sys.exit(main())
