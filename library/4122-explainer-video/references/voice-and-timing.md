# Voice and timing

## Voice

Set `VOICE_ID` in the scripts to any ElevenLabs voice you have access to — a stock voice id, or one you create with `fal-ai/elevenlabs/clone-voice`. Pick a voice that reads at a measured, natural pace; multilingual voices work across languages by just changing `language_code`.

Keep your own voice ids out of this repo — put them in each script's `CONFIG` block locally, not in committed docs.

## Cloning a voice (optional)

To clone: provide a clean speech sample of **at least ~10 seconds** (upload a `wav`/`mp3` with `fal_client.upload_file`), then call `fal-ai/elevenlabs/clone-voice` with `remove_background_noise: true`. For best results use ~30s of clean, single-speaker audio with no background music; if your source has noisy stretches, cut a few clean windows and concatenate them (mono, 44.1kHz) before uploading. Verify the clone by generating a test line and transcribing it (`fal-ai/whisper` or `scribe-v2`) — the text should come back accurately.

## Single-pass TTS (never per-sentence)

Join all scene sentences with spaces and generate the WHOLE narration in one `eleven-v3` call. This gives natural inter-sentence pacing and one clean audio track to mux. Per-sentence TTS creates robotic joins and drift — avoid it.

Length calibration: `eleven-v3` reads fairly briskly, so ~30 short sentences ≈ 2 minutes. If the result is short, ADD SENTENCES rather than trying to slow the voice.

## Timestamp mapping (scenes → time windows)

Run `scribe-v2` on the narration, then split by cumulative word-count proportion:

```python
words = [w for w in stt["words"] if w.get("type") == "word"]
audio_end = words[-1]["end"]
wc = [len(s_narration.split()) for s_narration in scene_texts]
total, N = sum(wc), len(words)
bounds, cum = [], 0
for c in wc:
    cum += c
    bounds.append(min(N, max(1, round(cum / total * N))))
scenes, prev = [], 0.0
for i, idx in enumerate(bounds):
    end = words[idx - 1]["end"] if i < len(scene_texts) - 1 else audio_end
    end = max(end, prev + 1.0)                    # every scene at least 1s
    scenes.append({"start": round(prev, 2), "end": round(end, 2), "dur": round(end - prev, 2)})
    prev = end
```

Properties: windows are contiguous and partition `[0, audio_end]`, so after per-scene trimming the concatenated video re-aligns exactly with the single narration track. Scene durations land ~2.5–5s each for short sentences — ideal for 4s/6s clips.

SFX placement also uses these windows: an effect belongs at `scenes[i]["start"]` of its matching scene.

Language codes: `eleven-v3` uses ISO 639-1 (`en`, `tr`, ...); `scribe-v2` uses the 3-letter form (`eng`, `tur`, ...).
