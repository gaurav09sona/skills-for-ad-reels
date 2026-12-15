#!/usr/bin/env python3
"""
Premiere-spec transcript JSON -> numbered utterances with timings.

An "utterance" is one attempt at a line. Whisper's own segments are close to
this already, but it breaks on its 30s window rather than on speech, so we
re-split on sentence ends and on silence gaps instead.

    ./build_utterances.py <transcript.json> <out.json> [--gap 0.55]
"""
import argparse
import json


def build(doc, gap):
    words = []
    for seg in doc["segments"]:
        words.extend(seg["words"])
    words.sort(key=lambda w: w["start"])

    utts, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        end = w["start"] + w["duration"]
        # break on a sentence end, on a real pause, or at the very end
        brk = w.get("eos") or nxt is None or (nxt["start"] - end) >= gap
        if brk and cur:
            utts.append(cur)
            cur = []
    if cur:
        utts.append(cur)

    out = []
    for idx, ws in enumerate(utts):
        start = ws[0]["start"]
        end = max(w["start"] + w["duration"] for w in ws)
        out.append({
            "i": idx,
            "start": round(start, 3),
            "end": round(end, 3),
            "text": " ".join(w["text"] for w in ws).strip(),
            "nwords": len(ws),
        })
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--gap", type=float, default=0.55)
    args = ap.parse_args()

    with open(args.src) as fh:
        doc = json.load(fh)
    utts = build(doc, args.gap)
    with open(args.dst, "w") as fh:
        json.dump(utts, fh, ensure_ascii=False, indent=1)
    print(f"{args.dst}: {len(utts)} utterances, "
          f"{sum(u['nwords'] for u in utts)} words, "
          f"ends {utts[-1]['end']:.1f}s")


if __name__ == "__main__":
    main()
