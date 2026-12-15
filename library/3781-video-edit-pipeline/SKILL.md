---
id: video-edit-pipeline
owners: [reel]
inputs: [script, visual_refs, voice_ref]
outputs: [edited_video]
tools: [davinci-resolve, kdenlive, shotcut, auto-editor, ffmpeg, opentimelineio, realesrgan, rife, topaz]
---

# Skill — Video Edit Pipeline

## Tool routing
- **Default NLE:** DaVinci Resolve (free; Studio $295 one-time unlocks AI).
- **OSS alt:** Kdenlive (Linux-friendly) / Shotcut.
- **Silence-cut automation:** Auto-Editor (OSS, auto-editor.com) — huge time-saver on VO / podcasts.
- **ffmpeg recipes** for programmatic assembly: concat demuxer, scale, loudnorm.
- **Upscale:** RealESRGAN (OSS) or Topaz (paid).
- **Interpolation (smooth motion):** RIFE / FILM — good for stills → video.
- **OpenTimelineIO** for programmatic timelines / cross-tool exchange.

## Stages
1. **Assembly:** VO/TTS over rough cut matching script beats.
2. **Pacing pass:** cuts every 1.5-3s for shorts, 5-10s for long-form.
3. **B-roll layer:** stock + AI-generated clips tied to script beats.
4. **Captions:** burn-in via `captioning`.
5. **Sound design:** music bed -18 to -24 LUFS under VO, SFX on interrupts.
6. **Loudness normalize:** -14 LUFS (YT/TikTok spec).
7. **Export:**
   - 9:16 1080×1920 H.264 CRF 18 for shorts
   - 16:9 1920×1080 60fps CRF 18 for long
   - 1:1 1080×1080 option for feed

## AI video generation layer (optional)
- **Local:** HunyuanVideo (best OSS quality), Wan2.1, LTX-Video (real-time on 4090), Mochi-1, CogVideoX-5B.
- **Cloud:** Kling 1.6/2.0 (best value + strong i2v), Runway Gen-4, Sora, Pika 2.0, Luma Dream Machine.
- **9:16 shorts pipeline:** FLUX still-frame → LTX-Video i2v → RealESRGAN upscale → RIFE interpolate → ffmpeg mux.

## QA gates
- [ ] No platform watermarks
- [ ] Audio peaks ≤ -1 dBFS
- [ ] Captions safe-zone respected
- [ ] First frame intentional (not black, not mid-blink)
- [ ] Music licensed
