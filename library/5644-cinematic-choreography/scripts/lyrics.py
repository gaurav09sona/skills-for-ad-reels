"""Reconcile timed recognition against lyric copy and known vocal windows, offline."""

import argparse
from difflib import SequenceMatcher
import json
import math
from pathlib import Path
import re
from board import transcript


def normalized(text):
    return re.sub(r"[\W_]", "", text.casefold())


def reconcile(rows, windows, copy=None, second=None):
    def inside(w):
        return any(w["end"] > a and w["start"] < z for a, z in windows)

    def agrees(word):
        return second is None or any(
            normalized(w["text"]) == normalized(word["text"])
            and abs(w["start"] - word["start"]) < 0.6
            for w in second
        )

    removed = [w for w in rows if not inside(w) or w["end"] <= w["start"]]
    timed = [w for w in rows if w not in removed]
    if not timed:
        raise ValueError("No timed vocals inside the selected ranges")
    for w in timed:
        a, z = next((a, z) for a, z in windows if w["end"] > a and w["start"] < z)
        w.update(start=max(a, w["start"]), end=min(z, w["end"]))
    if copy is None:
        return [dict(w, review=second is None or not agrees(w)) for w in timed], removed
    tokens = copy.split()
    if not tokens:
        raise ValueError("Supply the lyrics only, in performance order")
    alignment = SequenceMatcher(
        None,
        [normalized(w["text"]) for w in timed],
        list(map(normalized, tokens)),
        autojunk=False,
    )
    if not alignment.get_matching_blocks()[0].size:
        raise ValueError("Lyrics share no timing anchors with this recording")
    words = []
    for op, i, j, k, l in alignment.get_opcodes():
        if op == "equal":
            words.extend(
                dict(w, text=t, review=not agrees(w))
                for w, t in zip(timed[i:j], tokens[k:l])
            )
            continue
        removed.extend(timed[i:j])
        if l == k:
            continue
        start = (
            timed[i]["start"]
            if i < j
            else (timed[i - 1]["end"] if i else windows[0][0])
        )
        end = (
            timed[j - 1]["end"]
            if i < j
            else (timed[j]["start"] if j < len(timed) else windows[-1][1])
        )
        # A missed syllable often has no free time between consecutive ASR tokens.
        # Split its preceding cue only within a single vocal window and flag both.
        if i == j and end <= start and words and words[-1]["end"] == start:
            previous = words[-1]
            start = previous["start"] + (start - previous["start"]) / (l - k + 1)
            previous.update(end=start, review=True)
        if (
            end <= start
            or end - start > 2 * (l - k)
            or not any(a <= start < end <= z for a, z in windows)
        ):
            raise ValueError(
                f"Cannot safely time lyric near word {k + 1}. Supply corrected timed evidence."
            )
        step = (end - start) / (l - k)
        words.extend(
            dict(
                start=start + n * step, end=start + (n + 1) * step, text=t, review=True
            )
            for n, t in enumerate(tokens[k:l])
        )
    return words, removed


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("evidence", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument(
        "--vocals",
        nargs=2,
        type=float,
        action="append",
        required=True,
        metavar=("IN", "OUT"),
    )
    p.add_argument("--lyrics", type=Path)
    p.add_argument("--compare", type=Path)
    args = p.parse_args()
    data = json.loads(args.evidence.read_text())
    sha = data.get("exportSha256") or data.get("assetSha256")
    if not sha or any(
        not 0 <= a < z < math.inf or (i and a < args.vocals[i - 1][1])
        for i, (a, z) in enumerate(args.vocals)
    ):
        p.error(
            "Use source-bound evidence and ordered, non-overlapping vocal ranges in seconds"
        )
    words, removed = reconcile(
        transcript(args.evidence, sha),
        args.vocals,
        args.lyrics.read_text() if args.lyrics else None,
        transcript(args.compare, sha) if args.compare else None,
    )
    with args.output.open("x") as f:
        json.dump(
            dict(exportSha256=sha, words=words, excluded=removed, vocals=args.vocals),
            f,
            indent=2,
        )
    print(
        len(words),
        "words,",
        sum(w["review"] for w in words),
        "to check,",
        len(removed),
        "excluded or replaced",
    )
