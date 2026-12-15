#!/usr/bin/env python3
"""
summarize_transcript.py -- Convert a Premiere Pro JSON transcript into a
pipe-delimited sentence table for AI-assisted soundbite selection.

Splits each segment at sentence boundaries using the word-level `eos` flag,
so every row is one sentence with precise word-level timecodes.

Usage:
    python summarize_transcript.py transcript.json --fps 60

Output (pipe-delimited, printed to stdout):
    #|Speaker|Start|End|Duration|Text
    1|Speaker 3|00:00:00:39|00:00:03:56|00:00:03:17|Where all these people are lining up so early in the morning.
    2|Speaker 3|00:00:04:51|00:00:05:30|00:00:00:39|All of you in here.
"""

import json, sys, argparse
from pathlib import Path


def frames_to_tc(total_frames: int, fps: int) -> str:
    f = total_frames % fps
    total_s = total_frames // fps
    s = total_s % 60
    total_m = total_s // 60
    m = total_m % 60
    h = total_m // 60
    return f"{h:02d}:{m:02d}:{s:02d}:{f:02d}"


def seconds_to_frames(seconds: float, fps: int) -> int:
    return round(seconds * fps)


def main():
    parser = argparse.ArgumentParser(description="Convert Premiere JSON transcript to sentence table.")
    parser.add_argument("transcript", type=Path, help="Path to Premiere Pro JSON transcript")
    parser.add_argument("--fps", type=int, required=True, help="Timeline frame rate")
    args = parser.parse_args()

    with open(args.transcript, "r", encoding="utf-8") as f:
        data = json.load(f)

    speakers = {}
    for sp in data.get("speakers", []):
        speakers[sp["id"]] = sp.get("name", "Unknown")

    segments = data.get("segments", [])
    if not segments:
        print("No segments found.", file=sys.stderr)
        sys.exit(1)

    print("#|Speaker|Start|End|Duration|Text")

    row = 0
    for seg in segments:
        speaker = speakers.get(seg.get("speaker", ""), "Unknown")
        words = [w for w in seg.get("words", []) if w.get("type") == "word"]
        if not words:
            continue

        sentence_words = []
        sentence_start = None

        for w in words:
            if sentence_start is None:
                sentence_start = w["start"]
            sentence_words.append(w["text"])

            if w.get("eos", False):
                sentence_end = w["start"] + w.get("duration", 0)
                start_f = seconds_to_frames(sentence_start, args.fps)
                end_f = seconds_to_frames(sentence_end, args.fps)
                dur_f = end_f - start_f
                text = " ".join(sentence_words)
                row += 1
                print(f"{row}|{speaker}|{frames_to_tc(start_f, args.fps)}|{frames_to_tc(end_f, args.fps)}|{frames_to_tc(dur_f, args.fps)}|{text}")
                sentence_words = []
                sentence_start = None

        # Emit any remaining words without an eos flag
        if sentence_words:
            sentence_end = words[-1]["start"] + words[-1].get("duration", 0)
            start_f = seconds_to_frames(sentence_start, args.fps)
            end_f = seconds_to_frames(sentence_end, args.fps)
            dur_f = end_f - start_f
            text = " ".join(sentence_words)
            row += 1
            print(f"{row}|{speaker}|{frames_to_tc(start_f, args.fps)}|{frames_to_tc(end_f, args.fps)}|{frames_to_tc(dur_f, args.fps)}|{text}")

    last_seg = segments[-1]
    last_end = seconds_to_frames(last_seg["start"] + last_seg.get("duration", 0), args.fps)
    print(f"\n{row} sentences | last ends {frames_to_tc(last_end, args.fps)} | {last_end} frames @ {args.fps}fps", file=sys.stderr)


if __name__ == "__main__":
    main()
