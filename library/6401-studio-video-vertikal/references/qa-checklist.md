# QA Checklist (Mandatory, Max 3 Fix Rounds)

Extract at least 3 frames (start, middle, end) plus 1 frame at every scene change, and look at them directly.

- [ ] No low-poly, faceted, or jagged look; no deformed AI-video faces/hands; no strange artefacts
- [ ] Lighting is clear — not blown out or too dark; background is not empty/plain
- [ ] Style, palette, and fonts are consistent across scenes
- [ ] Text is readable, not cut off, inside the safe zones
- [ ] Motion is smooth; no jumps or objects passing through each other
- [ ] Audio is in sync, not clipping, music does not cover the narration
- [ ] Specs are correct (`ffprobe`): 1080x1920, 30 fps, duration as planned, audio present when it should be
- [ ] Face, hair, outfit, watch, and background match the character sheet for wahyu's series (see `consistent_vertical_video_series`); when in doubt, use that skill's per-clip frame check instead of this general one

Fix the CAUSE (script/prompt), re-render only the broken part, and check again. If problems remain after 3 rounds, hand over with an honest report of what is still wrong.

## Quick diagnosis

| Symptom | Common cause | Fix |
|---|---|---|
| Low-poly / faceted | no subdivision / smooth shading | Subsurf + smooth + bevel |
| Looks plastic / flat | single-colour material | vary roughness + bump + ColorRamp |
| AI video face/hands deformed | prompt too complex | simplify, camera further away, regenerate |
| Character changes between clips | no reference | reference image + image-to-video + same style bible |
| AI text broken | model weak at text | add text via route C / FFmpeg |
| Clips will not join | codec/fps differ | normalise first (route D) |
| Slow render | samples/resolution too high | lower samples, EEVEE, 50% preview |
| Dark / pale | weak light / View Transform | add key light, check AgX/exposure |
| Subtitles out of sync | assumed timing | re-transcribe with Whisper or recompute |
| Will not play on the platform | pixel format / codec | `-pix_fmt yuv420p`, H.264 + AAC |
