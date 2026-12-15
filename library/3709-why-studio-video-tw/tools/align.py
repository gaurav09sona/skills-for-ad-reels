#!/usr/bin/env python3
"""Find where each clip's narration starts and ends inside the full voiceover.

Usage: python3 align.py PROJECT_DIR [--model small.en]

Reads  PROJECT_DIR/plan/clips.json      ({"clips": [{"id": 1, "narration": "..."}, ...]})
       PROJECT_DIR/audio/voiceover.*    (wav/mp3/m4a)
Writes PROJECT_DIR/plan/timing.json     ({"duration": s, "clips": [{"id", "start", "end"}]})
"""
import argparse, difflib, glob, json, os, re, subprocess, sys


def words(text):
    text = re.sub(r"(?<=\d),(?=\d)", "", text.lower())
    return re.findall(r"[a-z0-9']+", text)


def load_audio(path):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--model", default="small.en")
    a = ap.parse_args()

    clips = json.load(open(os.path.join(a.project, "plan", "clips.json")))["clips"]
    vo = sorted(glob.glob(os.path.join(a.project, "audio", "voiceover.*")))
    if not vo:
        sys.exit("no audio/voiceover.* found")

    from faster_whisper import WhisperModel
    audio = load_audio(vo[0])
    duration = len(audio) / 16000
    model = WhisperModel(a.model, device="cpu", compute_type="int8")
    segs, _ = model.transcribe(audio, word_timestamps=True, vad_filter=True)
    heard = []  # (token, start)
    for s in segs:
        for w in s.words:
            for t in words(w.word):
                heard.append((t, w.start))

    script, owner = [], []
    for i, c in enumerate(clips):
        for t in words(c["narration"]):
            script.append(t)
            owner.append(i)

    sm = difflib.SequenceMatcher(None, script, [t for t, _ in heard], autojunk=False)
    match = {}
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            match[blk.a + k] = heard[blk.b + k][1]

    # first matched word of each clip gives its start; unmatched clips are interpolated
    starts = [None] * len(clips)
    for idx, i in enumerate(owner):
        if starts[i] is None and idx in match:
            first = owner.index(i)
            # back off by the number of unmatched words before this one, at ~0.4 s per word
            starts[i] = max(0.0, match[idx] - 0.4 * (idx - first))
    starts[0] = 0.0
    known = [i for i, s in enumerate(starts) if s is not None] + [len(clips)]
    for i in range(len(clips)):
        if starts[i] is None:
            lo = max(k for k in known if k < i)
            hi = min(k for k in known if k > i)
            t_hi = starts[hi] if hi < len(clips) else duration
            starts[i] = starts[lo] + (t_hi - starts[lo]) * (i - lo) / (hi - lo)
            print(f"warning: clip {clips[i]['id']} not heard clearly, start interpolated", file=sys.stderr)

    out = []
    for i, c in enumerate(clips):
        end = starts[i + 1] if i + 1 < len(clips) else duration
        out.append({"id": c["id"], "start": round(starts[i], 2), "end": round(end, 2)})
    json.dump({"duration": round(duration, 2), "clips": out},
              open(os.path.join(a.project, "plan", "timing.json"), "w"), indent=1)
    matched = len(match) / max(1, len(script))
    print(f"{len(clips)} clips aligned, {matched:.0%} of script words heard, voiceover {duration:.1f}s")
    long = [o for o in out if o["end"] - o["start"] > 10]
    for o in long:
        print(f"note: clip {o['id']} narration is {o['end'] - o['start']:.1f}s (over 10s), its clip will be slowed and held")


if __name__ == "__main__":
    main()
