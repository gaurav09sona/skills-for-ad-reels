#!/usr/bin/env python3
"""
whisper.cpp full-JSON  ->  Premiere Pro static transcript JSON.

Target spec: https://schemas.adobe.com/transcript/v1.0.0
(shipped as PremierePro_transcript_format_spec.json on the Adobe beta forum post).
Every field it marks required is emitted, and the schema is additionalProperties:false,
so nothing extra may be added.

    ./whisper_to_premiere_transcript.py <whisper.json> <out.json> [--speaker NAME] [--lang en-gb]

Import it in Premiere with the CLIP loaded in the Source Monitor:
    Text panel > Transcript tab > overflow (...) > Import > Import Static Transcript
Times are seconds from the start of the clip's media, so this attaches to the
source clip and Premiere maps it onto whatever cuts the sequence makes.
"""
import argparse
import json
import re
import sys
import uuid

# whisper emits these as ordinary tokens; they are not speech. Note the digits:
# the timestamp tokens are [_TT_100] etc, and without \d they glue onto the
# preceding word (they carry no leading space) and land in the transcript.
SPECIAL = re.compile(r"^\s*(\[[_A-Z0-9]+\]|<\|[^|]*\|>)\s*$")
SENTENCE_END = (".", "!", "?", "…")

# Fixed namespace so re-running produces the same speaker id rather than churning.
SPEAKER_NS = uuid.UUID("6ba7b810-9dad-11d1-80b4-00c04fd430c8")


def merge_tokens_to_words(tokens):
    """whisper splits mid-word ('Prem','iere'). A leading space starts a new word."""
    words = []
    for tok in tokens:
        text = tok.get("text", "")
        if not text or SPECIAL.match(text):
            continue
        off = tok.get("offsets") or {}
        start_ms, end_ms = off.get("from"), off.get("to")
        if start_ms is None or end_ms is None:
            continue
        prob = tok.get("p")
        prob = 1.0 if prob is None else max(0.0, min(1.0, float(prob)))

        if text.startswith(" ") or not words:
            words.append({
                "text": text.strip(),
                "start_ms": start_ms,
                "end_ms": end_ms,
                "probs": [prob],
            })
        else:
            w = words[-1]
            w["text"] += text
            w["end_ms"] = max(w["end_ms"], end_ms)
            w["probs"].append(prob)
    return [w for w in words if w["text"].strip()]


def build(whisper_json, speaker_name, language):
    speaker_id = str(uuid.uuid5(SPEAKER_NS, speaker_name))
    segments = []

    for seg in whisper_json.get("transcription", []):
        words = merge_tokens_to_words(seg.get("tokens", []))
        if not words:
            continue

        out_words = []
        for i, w in enumerate(words):
            text = w["text"].strip()
            if not text:
                continue
            start = w["start_ms"] / 1000.0
            dur = max(0.0, (w["end_ms"] - w["start_ms"]) / 1000.0)
            out_words.append({
                "confidence": round(sum(w["probs"]) / len(w["probs"]), 4),
                "duration": round(dur, 3),
                # last word of a segment always closes it, otherwise go on punctuation
                "eos": text.endswith(SENTENCE_END) or i == len(words) - 1,
                "start": round(start, 3),
                "tags": [],
                "text": text,
                "type": "word",
            })
        if not out_words:
            continue

        seg_start = out_words[0]["start"]
        seg_end = max(w["start"] + w["duration"] for w in out_words)
        segments.append({
            "duration": round(max(0.0, seg_end - seg_start), 3),
            "language": language,
            "speaker": speaker_id,
            "start": round(seg_start, 3),
            "words": out_words,
        })

    if not segments:
        sys.exit("no speech found in the whisper json")

    return {
        "language": language,
        "segments": segments,
        "speakers": [{"id": speaker_id, "name": speaker_name}],
    }


LANGS = {
    "en-us", "en-gb", "zh-hk", "cmn-hans", "cmn-hant", "es-es", "de-de", "fr-fr",
    "ja-jp", "pt-pt", "pt-br", "ko-kr", "it-it", "ru-ru", "hi-in", "nb-no", "sv-se",
    "nl-nl", "da-dk", "id-id", "th-th", "vi-vn", "ms-my", "tr-tr", "pl-pl", "fil-ph",
    "te-in", "ml-in", "pa-in", "??-??",
}


def validate(doc):
    """The schema is strict, so check the things Premiere will reject on."""
    problems = []
    if doc["language"] not in LANGS:
        problems.append(f"language {doc['language']!r} not in the spec enum")
    ids = {s["id"] for s in doc["speakers"]}
    for i, seg in enumerate(doc["segments"]):
        if seg["speaker"] not in ids:
            problems.append(f"segment {i}: speaker not declared in speakers[]")
        if seg["language"] not in LANGS:
            problems.append(f"segment {i}: bad language")
        if not seg["words"]:
            problems.append(f"segment {i}: empty words[]")
        for j, w in enumerate(seg["words"]):
            if not 0.0 <= w["confidence"] <= 1.0:
                problems.append(f"segment {i} word {j}: confidence out of range")
            if w["start"] < 0 or w["duration"] < 0:
                problems.append(f"segment {i} word {j}: negative timing")
            if w["type"] not in ("word", "punctuation"):
                problems.append(f"segment {i} word {j}: bad type")
    return problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--speaker", default="Speaker 1")
    ap.add_argument("--lang", default="en-gb")
    args = ap.parse_args()

    with open(args.src) as fh:
        whisper_json = json.load(fh)

    doc = build(whisper_json, args.speaker, args.lang)

    problems = validate(doc)
    if problems:
        for p in problems[:20]:
            print("INVALID:", p, file=sys.stderr)
        sys.exit(f"{len(problems)} schema problems, not writing")

    with open(args.dst, "w") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=1)

    nwords = sum(len(s["words"]) for s in doc["segments"])
    last = doc["segments"][-1]
    print(f"{args.dst}: {len(doc['segments'])} segments, {nwords} words, "
          f"ends {last['start'] + last['duration']:.1f}s")


if __name__ == "__main__":
    main()
