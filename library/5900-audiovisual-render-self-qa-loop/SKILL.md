---
name: audiovisual-render-self-qa-loop
description: Run a closed-loop video and audio self-QA workflow on rendered 3D animations, motion graphics, and UI or game captures - inspect the rendered timeline segment by segment without trusting CLI exit 0, log defects in a timecoded ledger separating observed frames and waveforms from inferred root causes, apply targeted scene or script fixes, and re-render only affected time windows until zero critical defects remain or the budget stops. Use when verifying or debugging a render output. Not for initial storyboarding or creative scripting from scratch.
metadata:
  tier: open
  level: L3
  domain: video-production
  install: optional
  keywords: [render qa, audiovisual qa, timecode ledger, ffmpeg, frame inspection, audio desync, targeted rerender, self-qa]
  verified-runtimes: [codex-cli]
---

# Audiovisual render self-QA loop

Headless render pipelines (Blender, Remotion, Unreal Sequencer, `ffmpeg`) often return `exit 0` on renders that still have lighting pops, geometry clips, dropped frames, HUD collisions, or audio desync. Treat `exit 0` strictly as process completion, never as quality verification.

## Steps

1. **Reject `exit 0` explicitly as QA evidence.** Explicitly state that CLI `exit 0` proves only process completion and is **rejected** as visual or audio quality proof. Do not mark any visual or audio check as passing until rendered frames and audio waveforms are actually inspected.
2. **Inspect the timeline segment by segment.** Split the rendered duration into contiguous windows (for example 2-5 second chunks plus cut boundaries) and extract inspection artifacts:
   - Video: contact sheets or sampled PNG frames around cuts, camera moves, and reported timestamps (`ffmpeg -ss <start> -t <dur> -i <video> ...`).
   - Audio: waveform/peak envelope, `ebur128` loudness stats, and onset timestamps against visual event frames.
   - If actual video files, frames, or audio tracks were not supplied or opened in the current session, explicitly explain that no media was supplied/opened and mark **actual video frames, full timeline segments, and audio waveforms** as `NOT INSPECTED` / `NOT VERIFIED`, providing the exact extraction commands instead of inventing observations.
3. **Maintain a timecoded defect ledger.** Log **every** Visual and Audio defect row with the literal bracketed timestamp window **`[HH:MM:SS.ms - HH:MM:SS.ms]`** (for example `[00:00:08.000 - 00:00:10.500]` or `[00:00:00.000 - 00:00:18.000]` if an audio offset/spike spans the full uninspected clip until measured—never leave any Visual or Audio row without a bracketed `[HH:MM:SS.ms - HH:MM:SS.ms]` window), media track (`Visual` or `Audio`), category, severity (`critical` / `minor`), observed evidence, and inferred root cause:
   - Visual categories: `frame stutter / dropped frame`, `Z-fighting / lighting pop`, `camera clip`, `HUD overlap`.
   - Audio categories: `click / pop`, `loudness jump`, `A/V lip or event desync`.
4. **Separate observation from inferred root cause.** Keep two distinct columns or fields for every defect:
   - **Observed evidence:** only what was directly seen in frames, user-reported timestamps, or measured waveform/dB/ms deltas.
   - **Inferred root cause:** hypothesis in the scene, shader, keyframe, collider, or timeline script (labelled as inferred until confirmed by source or test).
5. **Apply targeted fixes and scoped window re-renders.** Fix the specific script, timeline offset, camera spline, or light keyframe causing each critical defect. Re-render **only the affected timecode windows** (with small pre/post boundary padding, such as `+/- 0.5s` or `+/- 15 frames`), splice or inspect those segments directly, and verify each defect closes. Avoid full-timeline blind re-renders during iteration.
6. **Enforce loop termination.** Repeat the inspect-fix-verify loop only until either:
   - zero `critical` defects remain across all affected windows (plus a final stitch check), or
   - the iteration/time budget cap is reached (escalate remaining defects with the updated ledger).

## Output

Provide:
1. Verification posture explicitly rejecting CLI `exit 0` as proof of visual or audio correctness, explaining that no media was supplied, and marking actual video frames, full timeline segments, and audio waveforms as `NOT INSPECTED` / `NOT VERIFIED`.
2. A timecoded defect ledger table where EVERY row uses exact bracketed `[HH:MM:SS.ms - HH:MM:SS.ms]` format in the timecode column (`Timecode`, `Track`, `Category`, `Severity`, `Observed Evidence`, `Inferred Root Cause`, `Verification Status`).
3. Targeted fix plan and exact windowed re-render / `ffmpeg` inspection commands for only the affected segments, plus explicit stop criteria.
