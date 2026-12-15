#!/usr/bin/env python3
"""
transcribe_crisper.py — SOTA VERBATIM transcript WITH tight word timestamps, from ONE
model: CrisperWhisper (native). Researched + adversarially verified pipeline.

Why this exact setup (each line fixes a real failure we hit):
  - CrisperWhisper transcribes EVERY spoken word — fillers ("uh"/"um"), stutters, false
    starts, repeated retakes — which plain Whisper/large-v3 silently drops (so the editor
    can compare repeats and cut bad takes).
  - Run the transformers FORK (github.com/nyrahealth/transformers@crisper_whisper) in an
    ISOLATED venv (~/.cache/edit-reels/crisper-venv). NOT faster_CrisperWhisper: its model
    card says "timestamp accuracy cannot be guaranteed" — that was the loose-timestamp bug.
    The fork also pins the transformers version whose word-timestamp code works (stock 4.57
    crashes in _extract_token_timestamps).
  - device=cpu, torch.float32 (fp16 is CUDA-only; ~3 GB RAM), batch_size=1 (fp32 OOMs when
    batched), return_timestamps="word" (read WORD level, never segment level).
  - adjust_pauses_for_hf_pipeline_output(): CrisperWhisper's documented heuristic — splits
    pauses >0.12s between neighbors and CAPS padding at 160 ms, so word edges stop swallowing
    surrounding silence. This is THE fix for the "huge gaps before/after words".
  - CrisperWhisper's native DTW-on-cross-attention timestamps BEAT WhisperX/wav2vec2 on noisy
    audio (Interspeech 2024, arXiv 2408.16589, Table 1), so we do NOT realign. wav2vec2/MMS
    alignment is only a fallback (and torchaudio.forced_align is deprecated in torch 2.8).

Writes WhisperX-format JSON ({"segments":[{"words":[{word,start,end}]}]}) so
correct_takes.py and cut_from_words.py consume it unchanged.

  ~/.cache/edit-reels/crisper-venv/bin/python transcribe_crisper.py AUDIO.wav OUT.json
"""
import sys, json, subprocess
import numpy as np
import torch
from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor, pipeline

MODEL_ID = "nyrahealth/CrisperWhisper"
PAUSE_MARKS = " .,?!;:…"   # leading pause/space markers CrisperWhisper puts on tokens


def clean(tok):
    return (tok or "").strip().lstrip(PAUSE_MARKS).strip()


def decode_16k_mono(path):
    """Decode to 16 kHz mono float32 via ffmpeg (bypasses torchcodec, whose dylibs can't
    find this box's ffmpeg 8)."""
    raw = subprocess.run(
        ["ffmpeg", "-v", "0", "-i", path, "-ac", "1", "-ar", "16000",
         "-f", "f32le", "-"], check=True, stdout=subprocess.PIPE).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def adjust_pauses_for_hf_pipeline_output(pipeline_output, split_threshold=0.12):
    """nyrahealth/CrisperWhisper utils.py — redistribute pauses up to split_threshold
    evenly between adjacent words (caps the padding so edges don't inflate into silence).
    None-guarded for chunk-boundary timestamps."""
    chunks = pipeline_output["chunks"].copy()
    for i in range(len(chunks) - 1):
        cs, ce = chunks[i]["timestamp"]
        ns, ne = chunks[i + 1]["timestamp"]
        if ce is None or ns is None:
            continue
        pause = ns - ce
        if pause > 0:
            d = split_threshold / 2 if pause > split_threshold else pause / 2
            chunks[i]["timestamp"] = (cs, ce + d)
            chunks[i + 1]["timestamp"] = (ns - d, ne)
    pipeline_output["chunks"] = chunks
    return pipeline_output


def main():
    audio_path, out_json = sys.argv[1], sys.argv[2]

    model = AutoModelForSpeechSeq2Seq.from_pretrained(
        MODEL_ID, torch_dtype=torch.float32, low_cpu_mem_usage=True, use_safetensors=True)
    model.to("cpu")
    proc = AutoProcessor.from_pretrained(MODEL_ID)
    pipe = pipeline(
        "automatic-speech-recognition", model=model,
        tokenizer=proc.tokenizer, feature_extractor=proc.feature_extractor,
        chunk_length_s=30, batch_size=1, return_timestamps="word",
        torch_dtype=torch.float32, device="cpu")

    res = pipe({"raw": decode_16k_mono(audio_path), "sampling_rate": 16000})
    res = adjust_pauses_for_hf_pipeline_output(res)

    words = []
    for c in res["chunks"]:
        t = clean(c.get("text", ""))
        s, e = c["timestamp"]
        if t and s is not None and e is not None:
            words.append({"word": t, "start": float(s), "end": float(e)})

    json.dump({"segments": [{"words": words}]}, open(out_json, "w"))
    print(f"CrisperWhisper native: {len(words)} verbatim words, tight timestamps -> {out_json}")
    print("full text:\n" + " ".join(w["word"] for w in words))


if __name__ == "__main__":
    main()
