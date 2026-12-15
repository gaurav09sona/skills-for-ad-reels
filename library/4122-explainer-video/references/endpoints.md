# Endpoints (exact args, verified in production)

All via `fal_client` with `FAL_KEY` in env.

## Voice clone — `fal-ai/elevenlabs/clone-voice`

```python
r = fal_client.subscribe("fal-ai/elevenlabs/clone-voice", arguments={
    "audio_urls": [sample_url],          # >=10s of clean speech; upload with fal_client.upload_file
    "remove_background_noise": True,
})
voice_id = r["voice_id"]
```

The clone is deleted after 7 days unless used with a TTS endpoint at least once.

## TTS — `fal-ai/elevenlabs/tts/eleven-v3`

```python
r = fal_client.subscribe("fal-ai/elevenlabs/tts/eleven-v3", arguments={
    "text": full_narration,              # the WHOLE script in one call
    "voice": voice_id,
    "stability": 0.5,
    "apply_text_normalization": "auto",
    "language_code": "tr",               # or "en" etc (ISO 639-1)
    "timestamps": True,                  # optional word timestamps in the response
})
audio_url = r["audio"]["url"]
```

## STT — `fal-ai/elevenlabs/speech-to-text/scribe-v2`

```python
r = fal_client.subscribe("fal-ai/elevenlabs/speech-to-text/scribe-v2", arguments={
    "audio_url": audio_url,
    "language_code": "tur",              # NOTE: 3-letter here ("tur", "eng")
    "diarize": False,
    "tag_audio_events": False,
})
words = [w for w in r["words"] if w.get("type") == "word"]   # {text, start, end}
```

## Image-to-video PRIMARY — `fal-ai/veo3.1/lite/image-to-video`

```python
r = fal_client.subscribe("fal-ai/veo3.1/lite/image-to-video", arguments={
    "image_url": scene_image_url,        # should be >=720p, 16:9 or 9:16
    "prompt": motion_prompt,
    "duration": "6s",                    # enum: "4s" | "6s" | "8s" — pick >= scene duration
    "aspect_ratio": "16:9",
    "resolution": "720p",                # or "1080p"
    "generate_audio": False,             # we supply our own narration
    "auto_fix": True,
})
video_url = r["video"]["url"]
```

~$0.05/second. Content policy: refuses realistic babies-near-water and violence even at `safety_tolerance: "6"` ("model did not generate the expected output"); cute doodle-style images usually pass.

## Image-to-video FALLBACK — `xai/grok-imagine-video/v1.5/image-to-video`

```python
r = fal_client.subscribe("xai/grok-imagine-video/v1.5/image-to-video", arguments={
    "image_url": scene_image_url,
    "prompt": motion_prompt,
    "duration": 6,                       # INTEGER; schema allows 1-15, use 2-15 in practice
    "resolution": "720p",                # 480p | 720p | 1080p
})
video_url = r["video"]["url"]
```

Much more permissive than Veo: in a grok-only run it generated all 31 scenes (including babies + battle) with zero refusals. Note the converse too: once scene images became cute doodles, Veo itself also passed 31/31 — so the fallback mostly matters for realistic-leaning imagery. Second fallback if ever needed: `fal-ai/kling-video/v2.5-turbo/pro/image-to-video` (`duration` string "5"/"10", `cfg_scale` 0.5).

## Music — `fal-ai/elevenlabs/music`

```python
r = fal_client.subscribe("fal-ai/elevenlabs/music", arguments={
    "prompt": "gentle cinematic underscore, soft strings, understated, no vocals",
    "force_instrumental": True,
    "music_length_ms": int(video_seconds * 1000),   # 3000..600000
})
music_url = r["audio"]["url"]
```

## Sound effects — `fal-ai/elevenlabs/sound-effects/v2`

```python
r = fal_client.subscribe("fal-ai/elevenlabs/sound-effects/v2", arguments={
    "text": "a single sharp sword swoosh slash",
    "duration_seconds": 1.5,             # 0.5..22
    "prompt_influence": 0.4,
})
sfx_url = r["audio"]["url"]
```

## Scene images — `fal-ai/krea-2/turbo/lora`

See the companion `krea-2-lora` skill (separate repo) for full prompting guidance. For video use `image_size {"width":1920,"height":1080}`, LoRA scale 1.0, and put artifact exclusions in the positive prompt ("no visible pen, no hand, ...") — the endpoint has no `negative_prompt` input.
