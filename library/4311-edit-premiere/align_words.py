#!/usr/bin/env python3
"""
align_words.py — snap a verbatim transcript's word boundaries TIGHT to the audio with
wav2vec2 forced alignment (WhisperX's align stage).

Why: CrisperWhisper gives us every word (fillers, stutters, retakes) but its native word
END timestamps stretch across the following silence (a pre-pause word can read 3-11s),
which makes the cutter keep dead air. wav2vec2 forced alignment re-times every word tight
to the acoustics — it's exactly what made the original WhisperX cut's L-cuts perfect.
Aligning the VERBATIM text (stutters included) is fine: CTC blank tokens keep repeated
words ("local local") as distinct spans. To avoid wav2vec2's known drift on long spans we
segment per-utterance using the (reliable) word START times, never one multi-minute blob.

  <whisperx-venv>/bin/python align_words.py VERBATIM.json AUDIO.wav OUT.json

Run with the whisperx venv (has whisperx + a working torchaudio.forced_align under torch 2.8).
"""
import sys, json
import whisperx

START_GAP = 0.6   # split into a new align-segment when word starts are farther apart than this
PAUSE_MARKS = " .,?!;:…"


def clean(tok):
    return (tok or "").strip().lstrip(PAUSE_MARKS).strip()


def main():
    words_json, audio_path, out_json = sys.argv[1], sys.argv[2], sys.argv[3]
    words = [w for s in json.load(open(words_json))["segments"]
             for w in s.get("words", []) if w.get("start") is not None]

    # Build align-segments from clean word STARTS (ends are unreliable/inflated).
    segs, cur = [], None
    for w in words:
        if cur is None or w["start"] - cur["_ls"] > START_GAP:
            if cur:
                segs.append(cur)
            cur = {"start": max(0.0, w["start"] - 0.05), "end": w["end"],
                   "text": w["word"].strip(), "_ls": w["start"]}
        else:
            cur["text"] += " " + w["word"].strip()
            cur["end"] = w["end"]
            cur["_ls"] = w["start"]
    if cur:
        segs.append(cur)
    for s in segs:
        del s["_ls"]

    audio = whisperx.load_audio(audio_path)
    model_a, meta = whisperx.load_align_model(language_code="en", device="cpu")
    res = whisperx.align(segs, model_a, meta, audio, "cpu", return_char_alignments=False)

    out = []
    for s in res["segments"]:
        for w in s.get("words", []):
            t = clean(w.get("word", ""))
            if t and w.get("start") is not None and w.get("end") is not None:
                out.append({"word": t, "start": float(w["start"]), "end": float(w["end"])})

    json.dump({"segments": [{"words": out}]}, open(out_json, "w"))
    durs = [w["end"] - w["start"] for w in out]
    durs.sort()
    print(f"aligned {len(out)}/{len(words)} words -> {out_json}")
    print(f"word dur: median {durs[len(durs)//2]:.3f}s | max {durs[-1]:.3f}s "
          f"| >0.6s: {sum(1 for d in durs if d > 0.6)}")


if __name__ == "__main__":
    main()
