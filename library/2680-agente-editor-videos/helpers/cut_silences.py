"""Build a silence-cut EDL from a word-level transcript.

Reads the cached Scribe transcript for a single source and produces an
`edl.json` that removes every silence gap, snapping every cut edge to a word
boundary (Hard Rule 6). This is the "cut all the silences / make it flow" pass.

How it works:
  - Loads `<edit_dir>/transcripts/<stem>.json` (run `transcribe.py` first).
  - Walks consecutive words. Any inter-word gap LARGER than `--collapse`
    becomes a cut: the run ends and a new segment starts after the gap.
  - Gaps SMALLER than `--collapse` are kept (natural speech rhythm — cutting
    them clips into the words themselves and sounds robotic).
  - Each segment is padded by `--pad` on both edges to absorb Scribe's
    50-100ms timestamp drift, so collapsed gaps land at ~2*pad in the output.
  - `--exclude START-END` drops a span entirely — use it for false starts /
    retakes (e.g. a sentence the speaker began, abandoned, and restarted).

Fluidity levels (taste, not law):
  - Natural / breathing:  --collapse 0.16 --pad 0.045   (keeps clause pauses)
  - Tight / snappy:       --collapse 0.10 --pad 0.035   (jump-cut, near-zero silence)

Floor: after a tight pass, any silence the audio still shows below ~0.20s is
intra-word quiet (soft consonants, micro-breaths), NOT a removable pause. Going
below ~0.08 collapse cuts into spoken syllables. To go faster past that point,
speed up tempo (atempo) instead — a different operation.

Usage:
    python helpers/cut_silences.py <video>
    python helpers/cut_silences.py <video> --collapse 0.10 --pad 0.035
    python helpers/cut_silences.py <video> --exclude 75.66-77.62 --exclude 12.0-13.5
    python helpers/cut_silences.py <video> --edit-dir /custom/edit -o edl.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def parse_exclude(spec: str) -> tuple[float, float]:
    """Parse a 'START-END' span (seconds) into a (start, end) float tuple."""
    try:
        a, b = spec.split("-", 1)
        start, end = float(a), float(b)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"--exclude expects START-END (e.g. 75.66-77.62), got: {spec!r}"
        )
    if end <= start:
        raise argparse.ArgumentTypeError(f"--exclude END must be > START: {spec!r}")
    return (start, end)


def load_words(transcript_path: Path) -> list[dict]:
    """Return the word-level tokens (those with real timestamps) from a Scribe JSON."""
    data = json.loads(transcript_path.read_text())
    words = [
        w
        for w in data.get("words", [])
        if w.get("type") == "word" and w.get("start") is not None and w.get("end") is not None
    ]
    words.sort(key=lambda w: w["start"])
    return words


def build_ranges(
    words: list[dict],
    collapse: float,
    pad: float,
    excludes: list[tuple[float, float]],
) -> list[dict]:
    """Group words into kept segments, cutting wherever a gap exceeds `collapse`."""
    kept = [
        w
        for w in words
        if not any(lo <= w["start"] < hi for lo, hi in excludes)
    ]
    if not kept:
        sys.exit("no words left after exclusions — nothing to cut")

    runs: list[list[dict]] = [[kept[0]]]
    for prev, nxt in zip(kept, kept[1:]):
        if nxt["start"] - prev["end"] > collapse:
            runs.append([nxt])
        else:
            runs[-1].append(nxt)

    ranges: list[dict] = []
    for run in runs:
        start = round(max(0.0, run[0]["start"] - pad), 3)
        end = round(run[-1]["end"] + pad, 3)
        quote = " ".join(t.get("text", "") for t in run).strip()
        ranges.append({"start": start, "end": end, "quote": quote[:80]})
    return ranges


def main() -> None:
    ap = argparse.ArgumentParser(description="Build a silence-cut EDL from a transcript")
    ap.add_argument("video", type=Path, help="Path to the source video")
    ap.add_argument("--edit-dir", type=Path, default=None,
                    help="Edit dir (default: <video_parent>/edit)")
    ap.add_argument("--collapse", type=float, default=0.12,
                    help="Cut any inter-word gap larger than this (seconds). "
                         "0.16 natural, 0.10 tight. Default 0.12.")
    ap.add_argument("--pad", type=float, default=0.04,
                    help="Padding per segment edge in seconds (default 0.04). "
                         "Output inter-segment gap ~= 2*pad.")
    ap.add_argument("--exclude", type=parse_exclude, action="append", default=[],
                    metavar="START-END",
                    help="Drop this span entirely (false starts/retakes). Repeatable.")
    ap.add_argument("--grade", type=str, default="none",
                    help="Grade preset or raw ffmpeg filter for the EDL (default none).")
    ap.add_argument("-o", "--output", type=Path, default=None,
                    help="EDL output path (default: <edit_dir>/edl.json)")
    args = ap.parse_args()

    video = args.video.resolve()
    if not video.exists():
        sys.exit(f"video not found: {video}")

    edit_dir = (args.edit_dir or (video.parent / "edit")).resolve()
    transcript = edit_dir / "transcripts" / f"{video.stem}.json"
    if not transcript.exists():
        sys.exit(f"transcript not found: {transcript}\nRun: python helpers/transcribe.py {video}")

    words = load_words(transcript)
    if not words:
        sys.exit(f"no word-level tokens in {transcript}")

    ranges = build_ranges(words, args.collapse, args.pad, args.exclude)
    for r in ranges:
        r["source"] = video.stem
    # source-first key order for readability
    ranges = [{"source": r["source"], "start": r["start"], "end": r["end"],
               "quote": r["quote"]} for r in ranges]

    total = round(sum(r["end"] - r["start"] for r in ranges), 2)
    edl = {
        "version": 1,
        "sources": {video.stem: str(video)},
        "ranges": ranges,
        "grade": args.grade,
        "overlays": [],
        "total_duration_s": total,
    }

    out_path = (args.output or (edit_dir / "edl.json")).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(edl, ensure_ascii=False, indent=2))

    src_total = round(words[-1]["end"] - words[0]["start"], 2)
    excl = ", ".join(f"{lo:g}-{hi:g}" for lo, hi in args.exclude) or "none"
    print(f"wrote {out_path}")
    print(f"  segments: {len(ranges)}   collapse: {args.collapse}s   pad: {args.pad}s   exclude: {excl}")
    print(f"  duration: ~{total}s  (speech span was ~{src_total}s)")


if __name__ == "__main__":
    main()
