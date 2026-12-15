#!/usr/bin/env python3
"""
correct_takes.py — Descript-style "remove retakes" over a WhisperX word-level
transcript, using Claude. When the speaker flubs a line and re-says it, this keeps
the LAST complete take and marks the earlier attempts (+ abandoned false starts and
stutters) for removal — exactly how Descript / TimeBolt / Phantom Editor do it
(semantic, not just acoustic). Writes a cleaned WhisperX-format JSON that
cut_from_words.py then cuts, so the flubbed takes never reach the timeline.

Usage:
  <venv>/bin/python correct_takes.py WORDS_JSON OUT_JSON
Needs ANTHROPIC_API_KEY in the environment.
"""
import sys, json
import anthropic
import lf_trace  # noqa: F401  opt-in Langfuse tracing (no-op unless configured)

MODEL = "claude-opus-4-8"

SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "clusters": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "region_first": {"type": "integer"},
                    "region_last": {"type": "integer"},
                    "keep_first": {"type": "integer"},
                    "keep_last": {"type": "integer"},
                    "kept_text": {"type": "string"},
                    "reason": {"type": "string"},
                },
                "required": ["region_first", "region_last",
                             "keep_first", "keep_last", "kept_text", "reason"],
            },
        }
    },
    "required": ["clusters"],
}

SYSTEM = """You clean a raw VERBATIM talking-head reel transcript for a video editor.
The speaker recorded in one continuous take and repeatedly flubs a line, stutters, or
trails off into a false start before re-saying it. The transcript captures EVERY
attempt verbatim (e.g. "Local local models win on local models win on privacy" — the
speaker stumbled, then said it cleanly). Your job: for each flubbed spot, pick the ONE
clean take to keep so the rest can be cut.

You do NOT return "what to remove". For each flub you return a CLUSTER:
- region_first / region_last: the FULL span of the messy spot — from the FIRST word of
  the FIRST (bad) attempt through the LAST word of the final (good) attempt. Everything
  in this span is either a bad attempt or the keeper.
- keep_first / keep_last: the exact span of the ONE complete, fluent take to KEEP,
  which MUST lie inside [region_first, region_last].
- kept_text: the exact words from keep_first..keep_last, space-joined. This must read as
  a grammatical, complete phrase on its own.
Everything in the region OUTSIDE [keep_first, keep_last] is removed.

Rules:
- Prefer the LAST complete fluent attempt as the keeper (best delivery, fullest version).
- The keeper must be COMPLETE: dropping the bad attempts and splicing the keeper to the
  surrounding kept words must read cleanly with no missing words and no leftover stutter.
  Mentally read [word before region] + kept_text + [word after region] — it must be fluent.
- Each cluster covers ONE contiguous flub. Use several clusters for several flubs.
- Include filler tokens (um, uh, [UH]) inside the region so they're cut.
- Be precise, not conservative: capture every stutter/false start, but never delete a
  word the clean sentence needs. Do not touch intentional repetition for emphasis or
  list items.
- Indices refer to the [index] tags in the transcript."""

def main():
    words_json, out_json = sys.argv[1], sys.argv[2]
    data = json.load(open(words_json))
    words = [w for s in data.get("segments", []) for w in s.get("words", [])
             if w.get("start") is not None]
    numbered = " ".join(f"[{i}] {w['word'].strip()}" for i, w in enumerate(words))

    client = anthropic.Anthropic()
    msg = client.messages.create(
        model=MODEL,
        max_tokens=20000,          # adaptive thinking shares this budget; long retake-heavy reels
                                   # truncated the JSON at 8000 (unterminated string). 20000 stays
                                   # under the SDK non-streaming limit while giving ample headroom.
        thinking={"type": "adaptive"},
        system=SYSTEM,
        output_config={"format": {"type": "json_schema", "schema": SCHEMA}},
        messages=[{"role": "user", "content":
            "Numbered verbatim transcript:\n\n" + numbered +
            "\n\nReturn the flub clusters (region span + the one clean take to keep)."}],
    )
    if msg.stop_reason == "refusal":
        sys.exit("Model declined the request.")
    if msg.stop_reason == "max_tokens":
        sys.exit("correct_takes: response hit max_tokens (truncated JSON) — raise max_tokens.")
    text = "".join(b.text for b in msg.content if b.type == "text")
    clusters = json.loads(text)["clusters"]

    N = len(words)
    drop = set()
    print(f"words: {N}")
    for c in clusters:
        rf, rl = c["region_first"], c["region_last"]
        kf, kl = c["keep_first"], c["keep_last"]
        # clamp + sanity: keeper must lie inside region; skip nonsense
        if not (0 <= rf <= kf <= kl <= rl < N):
            print(f"  !! SKIP invalid cluster region[{rf}-{rl}] keep[{kf}-{kl}]: {c['reason']}")
            continue
        for i in list(range(rf, kf)) + list(range(kl + 1, rl + 1)):
            drop.add(i)
        actual = " ".join(words[i]["word"].strip() for i in range(kf, kl + 1))
        cut1 = " ".join(words[i]["word"].strip() for i in range(rf, kf))
        cut2 = " ".join(words[i]["word"].strip() for i in range(kl + 1, rl + 1))
        flag = "" if actual.lower() == c["kept_text"].strip().lower() else "  [kept_text≠indices!]"
        print(f"  region[{rf}-{rl}] keep[{kf}-{kl}]=\"{actual}\"{flag}")
        if cut1: print(f"      - cut before: \"{cut1}\"")
        if cut2: print(f"      - cut after:  \"{cut2}\"")
        print(f"      ({c['reason']})")

    # Keep words, flagging each kept word that has a removed word immediately before
    # it: `cut_before` tells cut_from_words.py to force a HARD cut there (never bridge
    # the removed audio back in) and to clamp its breath-pad so a removed syllable
    # doesn't bleed across. Without this, a removed stutter shorter than GAP plays anyway.
    kept = []
    prev_orig = -2
    for i, w in enumerate(words):
        if i in drop:
            continue
        ww = dict(w)
        if i != prev_orig + 1:                  # a gap in original indices = removal here
            ww["cut_before"] = True
        kept.append(ww)
        prev_orig = i
    json.dump({"segments": [{"words": kept}]}, open(out_json, "w"))
    print(f"\nkept {len(kept)} words (removed {N - len(kept)}), "
          f"{sum(1 for w in kept if w.get('cut_before'))} hard-cut boundaries:")
    print(" ".join(w["word"].strip() for w in kept))

if __name__ == "__main__":
    main()
