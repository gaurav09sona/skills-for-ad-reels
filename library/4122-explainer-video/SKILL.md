---
name: explainer-video
description: Produce narrated educational/explainer videos (~2 min) on fal.ai using a custom Krea 2 style LoRA for scene images, ElevenLabs for voice (clone + single-pass eleven-v3 TTS + scribe-v2 word timestamps), Veo 3.1 Lite image-to-video with grok-imagine as fallback, ffmpeg stop-motion assembly, and ElevenLabs music + sound effects mixed under the narration. Use when the user wants an "eğitici video", "anlatım videosu", explainer video, narrated story video, or a video made with a trained LoRA style.
---

# Narrated explainer-video pipeline (fal.ai)

Fixed order: **script → voice → timestamps → scene images → clips → assembly → music+SFX → QA**. Everything hangs off one narration track; scene timing comes from STT word timestamps, so video and audio stay perfectly in sync.

Work in `/tmp/<project>/`. `FAL_KEY` in env. Long batches: `nohup ... > run.log 2>&1 &`, poll for `DONE`; one writer per file.

## Pipeline

1. **Script**: ~28–32 short sentences, ONE sentence per scene (each becomes one visual). ~30 sentences ≈ 1:45–2:10 depending on the voice. Store as a list of `(narration, image_prompt, motion_prompt)` triples — image and motion prompts must genuinely depict that sentence's event (never generic filler).

2. **Voice**: use the preferred ElevenLabs voice id (see [references/voice-and-timing.md](references/voice-and-timing.md)) or clone one with `fal-ai/elevenlabs/clone-voice`. Generate the ENTIRE narration in **one** `fal-ai/elevenlabs/tts/eleven-v3` call (single-pass = natural pacing; never per-sentence).

3. **Timestamps**: `fal-ai/elevenlabs/speech-to-text/scribe-v2` on the narration → word-level `start`/`end`. Map scenes to time by cumulative word-count proportion → contiguous `[start, end]` windows covering the whole track.

4. **Scene images**: one per scene via `fal-ai/krea-2/turbo/lora` at 1920×1080 with the style LoRA (scale 1.0). Rich scenes with real events + style anchor + negative prompt. Audit: brightness scan, style/eye check, no pen/hand. See [references/images-and-clips.md](references/images-and-clips.md).

5. **Clips**: **Veo 3.1 Lite primary** (`duration` 4s/6s/8s ≥ scene length, `generate_audio:false`), **grok-imagine v1.5 fallback** for anything Veo refuses. Motion prompt = the scene's real action, kept modest, with the stop-motion + no-pen + no-blink boilerplate appended.

6. **Assembly**: trim each clip to its exact scene duration, decimate to ~10 fps for the stop-motion look, concat with direct cuts (no transition effects), mux the narration. See [references/assembly-audio-qa.md](references/assembly-audio-qa.md).

7. **Music + SFX**: instrumental bed (`fal-ai/elevenlabs/music`) at ~0.11 volume with fades; `fal-ai/elevenlabs/sound-effects/v2` accents placed at the START timestamp of their matching scene, ~0.4 volume; `amix` + limiter.

8. **QA before delivering**: contact sheet of scene images, filmstrip of the final video, within-scene multi-frame checks (motion present? eyes unchanged?), end-frame pen scan, `volumedetect` (mix mean ≈ narration mean; max ≈ 0 dB no clip).

## Hard rules (user-mandated, learned the hard way)

- **Motion = small but REAL, in stop-motion style.** Scenes must contain actual movement of their subjects (not just camera zoom), but modest — and choppy/stepped like stop-motion, never smooth ("laps diye" motion is rejected). Enforce with both the motion prompt AND ~10 fps decimation in ffmpeg.
- **Never leave the trained style.** Simple style-locked prompts, no realism words, restate your style's character constants (whatever signature trait defines your look) in every image AND motion prompt. If the style has fixed facial features, lock them so the video model doesn't animate them (e.g. no blinking).
- **No pen / hand / notebook / spiral binding ever appears.** Both the image model and the video model try to add them for hand-drawn styles. Never use "hand-drawn / flipbook / frame-by-frame / sketch coming to life" in motion prompts (that summons the pencil); add the explicit ban clause instead; scan end-frames.
- **Scenes stay rich and varied** — every scene shows its actual event with a full setting; not 30 identical centered characters.
- **Direct cuts only**; total video length == narration length (`-shortest`).

## Files

- [references/endpoints.md](references/endpoints.md) — exact args for all 7 endpoints + pricing/refusal notes
- [references/voice-and-timing.md](references/voice-and-timing.md) — cloning, preferred voice, single-pass TTS, timestamp mapping algorithm
- [references/images-and-clips.md](references/images-and-clips.md) — scene design, image rules, motion prompt boilerplate, Veo/grok strategy
- [references/assembly-audio-qa.md](references/assembly-audio-qa.md) — ffmpeg assembly, stop-motion, music/SFX mixing, QA checklist
- [references/scripts.md](references/scripts.md) — runnable Python templates (as code blocks): `build_scenes.py`, `gen_clips.py`, `assemble.py`, `add_music_sfx.py`
