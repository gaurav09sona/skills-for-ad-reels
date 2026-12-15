# Anime animation QA checklist

## Character / 3D
- Prefer a VRM avatar with MToon, humanoid bones, facial expression presets and spring bones.
- Confirm runtime report detects `type: vrm` and non-zero bone/expression counts; otherwise label the avatar fallback.
- Check face front orientation, model scale, floor contact, foot origin and camera framing.

## Motion
- No accidental static hold longer than 4 frames at the selected FPS.
- Idle has subtle breathing/blinks/eye focus; action phases have distinct anticipation, strike, impact, follow-through and recovery.
- Walking: planted foot, alternating stride, hip counter-rotation and arm swing.
- Fight: attacker/defender both move; contact occurs at authored impact time; hit reactions are timed; screen direction stays readable; no foot sliding during planted frames.
- Camera: eased path with no jitter; impact shake is brief and fades.
- Compare contact-sheet frames around every beat, not only first/middle/last frames.

## Dialogue / lip-sync
- Uploaded audio waveform and duration stay unchanged.
- Timed viseme source is provider JSON when available; otherwise Rhubarb; otherwise transcript-derived or jaw-only fallback.
- Verify the right character moves only during their own lines.
- Check M/B/P closed-mouth shapes and transitions between vowel visemes.
- Do not report phoneme-accurate sync if only amplitude is available.

## Output
- Video and audio streams both present.
- FPS, resolution, duration and audio start/end match the project master timeline.
- Voice is clearly audible over the BGM; default music relation is -6 dB vs gated voice RMS.
- No black/frozen frames, missing model, clipped audio or silent dialogue.
