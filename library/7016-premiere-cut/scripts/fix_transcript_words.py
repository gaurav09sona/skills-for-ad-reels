#!/usr/bin/env python3
"""
Correct mis-heard words in a Premiere-spec transcript, in place, without
disturbing any timing.

    ./fix_transcript_words.py <transcript.json> [--apply]

Only 1:1 word swaps are allowed. Splitting or merging words would invalidate
the per-word start/duration that text-based editing relies on, so this refuses
to do it. Runs as a dry run unless --apply is passed.
"""
import argparse
import json
import re
import sys

# (wrong, right, skip_if_previous_word_is) -- EDIT THESE for your own vocabulary.
# Examples from real footage:
RULES = [
    # the script says "audit"; whisper hears "order" almost every time.
    # "in order to" is genuine English and must survive, hence the skip set.
    ("order", "audit", {"in"}),
    ("orders", "audits", {"in"}),
    # product names: the script says "n8n"; whisper hears "NAN".
    ("nan", "n8n", set()),
]


def match_case(src, dst):
    if src.isupper():
        return dst.upper()
    if src[:1].isupper():
        return dst[:1].upper() + dst[1:]
    return dst


def fix(doc, apply_changes):
    words = [w for seg in doc["segments"] for w in seg["words"]]
    changes = []
    for i, w in enumerate(words):
        prev = words[i - 1]["text"].strip(".,!?;:").lower() if i else ""
        core = re.sub(r"[^\w']", "", w["text"])
        for wrong, right, skip_prev in RULES:
            if core.lower() != wrong:
                continue
            if prev in skip_prev:
                continue
            new = w["text"].replace(core, match_case(core, right))
            changes.append((w["start"], w["text"], new))
            if apply_changes:
                w["text"] = new
            break
    return changes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    with open(args.src) as fh:
        doc = json.load(fh)

    changes = fix(doc, args.apply)
    for start, old, new in changes:
        print(f"  {start:8.2f}s  {old!r} -> {new!r}")

    if args.apply and changes:
        with open(args.src, "w") as fh:
            json.dump(doc, fh, ensure_ascii=False, indent=1)
        print(f"{args.src}: applied {len(changes)} corrections")
    else:
        print(f"{args.src}: {len(changes)} would change (dry run)"
              if not args.apply else f"{args.src}: nothing to change")


if __name__ == "__main__":
    main()
