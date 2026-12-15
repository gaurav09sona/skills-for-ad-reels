#!/usr/bin/env python3
"""
asr_provider.py — one API call to get word-level timestamps, emitted in the exact
aligned-JSON contract the edit-premiere downstream expects:
    {"segments": [{"words": [{"word","start","end"}, ...]}]}

Replaces the CrisperWhisper (transcribe) + WhisperX (forced-align) pair with a single
cloud STT call. Downstream (correct_takes -> refine_edges -> compose) is untouched.

Usage:
    asr_provider.py {deepgram|elevenlabs} AUDIO.wav OUT.json
Keys from env: DEEPGRAM_API_KEY / ELEVENLABS_API_KEY
"""
import sys, os, json, requests


def deepgram(wav):
    key = os.environ["DEEPGRAM_API_KEY"]
    # nova-3 = latest; filler_words keeps "uh"/disfluencies (needed so the retake
    # detector sees the false starts); punctuate gives Claude sentence boundaries.
    url = ("https://api.deepgram.com/v1/listen"
           "?model=nova-3&punctuate=true&filler_words=true&smart_format=false")
    with open(wav, "rb") as f:
        r = requests.post(url, headers={"Authorization": f"Token {key}",
                                        "Content-Type": "audio/wav"},
                          data=f.read(), timeout=600)
    r.raise_for_status()
    alt = r.json()["results"]["channels"][0]["alternatives"][0]
    out = []
    for w in alt["words"]:
        txt = w.get("punctuated_word") or w["word"]
        out.append((txt, float(w["start"]), float(w["end"])))
    return out


def elevenlabs(wav):
    key = os.environ["ELEVENLABS_API_KEY"]
    url = "https://api.elevenlabs.io/v1/speech-to-text"
    with open(wav, "rb") as f:
        r = requests.post(url, headers={"xi-api-key": key},
                          data={"model_id": "scribe_v1"},
                          files={"file": (os.path.basename(wav), f, "audio/wav")},
                          timeout=600)
    r.raise_for_status()
    out = []
    for w in r.json().get("words", []):
        if w.get("type") != "word":
            continue
        s, e = w.get("start"), w.get("end")
        if s is None or e is None:
            continue
        out.append((w["text"], float(s), float(e)))
    return out


def main():
    provider, wav, out_json = sys.argv[1], sys.argv[2], sys.argv[3]
    words = {"deepgram": deepgram, "elevenlabs": elevenlabs}[provider](wav)
    seg_words = []
    for txt, s, e in words:
        if not txt or not txt.strip():
            continue
        if e <= s:
            e = s + 0.02          # guard against zero/negative-length tokens
        seg_words.append({"word": txt, "start": s, "end": e})
    json.dump({"segments": [{"words": seg_words}]}, open(out_json, "w"))
    full = " ".join(w["word"].strip() for w in seg_words)
    print(f"{provider}: {len(seg_words)} words -> {out_json}")
    print("full text:\n" + full)


if __name__ == "__main__":
    main()
