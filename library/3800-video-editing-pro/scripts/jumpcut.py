#!/usr/bin/env python3
"""
jumpcut.py - remove silences / dead air from a talking-head or voice recording (jump cuts).

Finds the speech with ffmpeg silencedetect (or, better, with word timestamps from captions.py transcribe),
keeps it with small handles, shortens pauses instead of deleting them all (natural rhythm), and writes:
  - a cut list  {"source", "keep": [[src_start, src_end, dst_start], ...], "duration"}  (captions tracks and
    duck.keep read it to stay in sync), and
  - optionally job tracks: video events with alternating punch-ins (100 % / 112 %) that hide the jumps, and
    matching audio events with 15 ms fades (no clicks).

  python jumpcut.py talk.mp4 -o talk.cuts.json
  python jumpcut.py talk.mp4 --words talk.words.json --range 120 185 -o cuts.json --tracks tracks.json
  python jumpcut.py talk.mp4 --threshold -32 --min-silence 0.4 --keep-pause 0.15 --punch 1.12

Tips: pauses >= ~0.35 s read as dead air on shorts; keep 0.10-0.20 s so sentences still breathe. Cut on
words (--words) when you have a transcript: silencedetect also cuts breaths and room tone between words.
"""
import argparse
import json
import os
import re
import subprocess
import sys
for _s in (sys.stdout, sys.stderr):  # console-safe output: never crash on characters a legacy console can't show
    try:
        _s.reconfigure(errors="replace")
    except Exception:
        pass

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def speech_from_silence(path, start, end, threshold, min_sil):
    cmd = ["ffmpeg", "-hide_banner", "-nostats"]
    if start:
        cmd += ["-ss", str(start)]
    if end:
        cmd += ["-to", str(end)] if not start else ["-t", str(end - start)]
    cmd += ["-i", path, "-map", "0:a:0", "-af", "highpass=f=100,silencedetect=n=%sdB:d=%s" % (threshold, min_sil), "-f", "null", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    ss = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r.stderr)]
    se = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr)
    total = (end - start) if end else (int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) - (start or 0))
    sil = list(zip(ss, se + [total] * (len(ss) - len(se))))
    speech, t = [], 0.0
    for a, b in sil:
        if a > t:
            speech.append((t, a))
        t = b
    if t < total:
        speech.append((t, total))
    off = start or 0.0
    return [(a + off, b + off) for a, b in speech if b - a > 0.05]


def speech_from_words(words_path, start, end, max_gap):
    import captions as C
    ws = C.load_words(words_path)
    ws = [w for w in ws if (start is None or w["e"] > start) and (end is None or w["s"] < end)]
    regs = []
    for w in ws:
        s, e = max(w["s"], start or 0), min(w["e"], end or 1e9)
        if regs and s - regs[-1][1] <= max_gap:
            regs[-1][1] = e
        else:
            regs.append([s, e])
    return [tuple(r) for r in regs]


def build_keep(speech, pre, post, keep_pause, min_keep):
    """speech regions -> keep list with handles; consecutive regions closer than the handles are merged."""
    regs = []
    for a, b in speech:
        a2, b2 = max(0.0, a - pre), b + post
        if regs and a2 - regs[-1][1] < keep_pause:
            regs[-1][1] = max(regs[-1][1], b2)   # pause shorter than what we keep anyway: no cut
        else:
            regs.append([a2, b2])
    regs = [r for r in regs if r[1] - r[0] >= min_keep]
    keep, t = [], 0.0
    for i, (a, b) in enumerate(regs):
        keep.append([round(a, 3), round(b, 3), round(t, 3)])
        t += b - a
        if keep_pause > 0 and i + 1 < len(regs):
            t += 0.0   # the pause is inside the handles (pre+post); nothing extra is inserted
    return keep, round(t, 3)


def tracks_for(keep, src, punch, focus, fps):
    """VIDEO + AUDIO job tracks for the cut list (paths as given)."""
    v, a = [], []
    for i, (s, e, d) in enumerate(keep):
        L = round(e - s, 4)
        ev = {"file": src, "start": d, "length": L, "offset": s, "fit": "fill", "loop": False, "focus": focus}
        if i % 2 == 1 and punch > 1:
            ev["punch"] = punch           # alternate framing hides the jump
        v.append(ev)
        a.append({"file": src, "start": d, "length": L, "offset": s, "loop": False, "fadeIn": 0.015, "fadeOut": 0.015})
    return [{"type": "video", "name": "TALK", "events": v},
            {"type": "audio", "name": "VOICE", "voice": "normal", "events": a}]


def main():
    ap = argparse.ArgumentParser(description="Jump cuts: remove silences from a voice/talking-head clip.",
                                 epilog=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("media")
    ap.add_argument("-o", "--out", required=True, help="cut list JSON")
    ap.add_argument("--words", help="words.json from captions.py transcribe (more precise than silencedetect)")
    ap.add_argument("--range", nargs=2, type=float, metavar=("START", "END"), help="only this part of the source (s)")
    ap.add_argument("--threshold", type=float, default=-35, help="silence threshold dB (silencedetect mode)")
    ap.add_argument("--min-silence", type=float, default=0.35, help="shortest pause that gets cut (s)")
    ap.add_argument("--pre", type=float, default=0.12, help="handle before speech (s)")
    ap.add_argument("--post", type=float, default=0.12, help="handle after speech (s)")
    ap.add_argument("--keep-pause", type=float, default=0.15, help="pauses shorter than this are never cut (s)")
    ap.add_argument("--min-keep", type=float, default=0.25, help="drop kept pieces shorter than this (coughs, clicks)")
    ap.add_argument("--tracks", help="also write job tracks (VIDEO with alternating punch-ins + VOICE) to this JSON")
    ap.add_argument("--punch", type=float, default=1.12, help="punch-in scale on alternate cuts (1 = none)")
    ap.add_argument("--focus", nargs=2, type=float, default=[0.5, 0.4], help="focus point fx fy (0..1) for fill/punch")
    ap.add_argument("--src-path", help="path to write in the tracks (default: as given)")
    a = ap.parse_args()
    st, en = (a.range or (None, None))
    if a.words:
        speech = speech_from_words(a.words, st, en, max_gap=a.min_silence)
    else:
        speech = speech_from_silence(a.media, st, en, a.threshold, a.min_silence)
    keep, dur = build_keep(speech, a.pre, a.post, a.keep_pause, a.min_keep)
    src_len = (en - st) if a.range else (speech[-1][1] - speech[0][0] if speech else 0)
    d = {"source": os.path.basename(a.media), "range": a.range, "keep": keep, "duration": dur,
         "removed": round(src_len - dur, 3), "cuts": max(0, len(keep) - 1)}
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, indent=1)
    print("pieces: %d  duration: %.2fs (removed %.2fs) -> %s" % (len(keep), dur, d["removed"], a.out))
    if a.tracks:
        with open(a.tracks, "w", encoding="utf-8", newline="\n") as f:
            json.dump(tracks_for(keep, a.src_path or a.media, a.punch, list(a.focus), 30), f, indent=1)
        print("tracks ->", a.tracks)
    return 0


if __name__ == "__main__":
    sys.exit(main())
