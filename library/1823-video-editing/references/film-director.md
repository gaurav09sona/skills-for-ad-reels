---
name: film-director
description: Direct and produce a premium, fully-coded motion-graphics reel or video for the creator (emails, funnels, marketing) using the lemo-opuscar method — one strict style, treatment first, one timeline driving picture + score + foley, real-sample music, motion blur, and a scored review. Trigger for "make a reel", "best looking video", "pure motion graphic", "use a lemo style", "dossier style", or any request for a high-taste animated video. Example build: remotion/src/FirstSpam.tsx (composition FirstEmailFunnel-V2-Dossier).
---

# Film director workflow

Library: `references/lemo-opuscar/` (66 styles in `styles/<slug>/STYLE.md`, guides `DIRECTOR.md`, `TECHNIQUE.md`) and `references/mg-styles-15/` (15 styles, `rubric.md`). Read the chosen STYLE.md fully and keep every invariant.

## Order of work (never skip)
1. **Pick ONE style** that fits the topic (suggest 2–3 if unclear). Judge by: sound, rhythm, camera, directing — then looks.
2. **TREATMENT.md** in `films/<name>/` before opening the style's demo: 3 candidate structures + choice, logline/arc (setup → turn → ending), benchmark (learn / don't take), shot list with *why*, cue map at a fixed BPM, sound design table, type plan. Hook in 3 s. One signature shot. One native move of the medium at the peak.
3. **FACTS.md** for every factual claim (source URL + wording). Say "around" when sources disagree.
4. **Voice**: `scratchpad/tts_lines.py`-style — edge-tts per line (`en-GB-RyanNeural` deadpan, `en-US-AndrewNeural` warm), WordBoundary timings, each line snapped to the beat grid → `timeline.json`. If the creator records his own voice, use it + faster-whisper word timings instead.
5. **cues.json** = single source of truth: scenes, wipes, shakes, flashes, stamps, foley. Picture and score both read it.
6. **Score** (`films/<name>/score.py`, runs with `python score.py <LIB>`): lemo sampler (`core/audio/sampler.py`) with downloaded CC0 packs (VCSL, Karoryfer installed; VSCO2CE/FreePats/Salamander fetchable — download the tar from the GitHub release and verify sha256 yourself; their fetch script is blocked here). Synth kit/foley via `core/audio/sfx.py`. At least two real silences before peaks; music ducks under voice; voice ~10 dB over music; ffmpeg `loudnorm=I=-14:TP=-1`.
7. **Picture** in Remotion as a pure function of t (engine pattern: `src/dossier/Engine.tsx`): deterministic, seeded RNG, per-character pops with overshoot, styled caption bar carrying the spoken line, HUD, transitions inside the medium (dot wipe etc.), camera shake/flash on hits, beat pulse in groove sections, paper/texture as a multiply layer, `CameraMotionBlur` (samples 4, shutter 170) for the final.
8. **Review loop**: half-scale draft without blur → contact sheet every ~2 s → fix overflow/overlap/contrast/legibility → full render with blur → loudness (`ebur128`), `blackdetect`, whisper the final mix, compare against the style demo poster (≥4 of 6 must differ: structure, opening, signature shot, camera path, score shape, ending). Score with `references/mg-styles-15/rubric.md` dimensions; fix in one round.
9. **Deliver** to `out/` + `films/<name>/` with TREATMENT.md, FACTS.md, CREDITS (sampler `credits()` + images/fonts licences), source.

## Banned (reads as AI template)
Generic glows, neon gradients, bouncy everything, particles for no reason, piano+strings score, captions that just transcribe, subjects too small, text overflowing frame, a white flash > 0.5, hard-coded screen coordinates for tracked effects.
