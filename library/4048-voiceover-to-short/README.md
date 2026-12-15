# voiceover-to-short

Attach one voiceover. Get back two finished, QC-passed vertical Shorts — a voice-only
master first, then a music master.

This is an agent skill, not a library. It runs from Claude Code, Codex, Antigravity, or
anything else with a shell. You give it narration; it derives the topic, sources footage,
matches shots to meaning, builds word-timed captions, masters the audio, renders, and then
**measures whether the result is actually deliverable** before handing it over.

```
voiceover.wav
   └─ topic identification
   └─ word-timed transcription        (chunked ASR, coverage-checked)
   └─ authorized footage sourcing     (provenance recorded per clip)
   └─ semantic shot matching          (no repeated clips)
   └─ locked 1080x1920 / 60fps layout
   └─ restrained audio mastering
   └─ render
   └─ 9 QC gates ───────────────────► out/final.mp4          (voice only)
                                      out/final_v2_music.mp4 (music master)
```

## Why this exists

Most "AI video" pipelines generate something and hand it to you. The failure modes are
invisible until a viewer finds them: a clip repeated forty seconds apart, captions drifting
off the spoken word, a black frame at the loop seam, a gameplay HUD bleeding into the safe
area, audio that clips on the first consonant.

This pipeline encodes those failure modes as **gates that fail the build**.

## The QC gates

Nine gates run on both masters. A Short is not delivered until every one passes and the
evidence package is complete.

| Gate | Checks |
|---|---|
| 1 | Voiceover and transcript — ASR coverage against the source audio |
| 2 | Sources, rights, and independence |
| 3 | Semantic visual match — does the shot mean what the line says |
| 4 | Pixel layout and crop |
| 5 | Captions — word timing, page breaks, safe area |
| 6 | Audio — levels, seams, mastering |
| 7 | Video encoding, timing, and color |
| 8 | Platform-overlay verification |
| 9 | Human end-to-end watch |

Each gate is backed by a script that produces measurable output, not a judgement call:

```
check_black.py          check_gameplay_rect.py   check_repeats.py
precheck_repeats.py     loop_seam.py             rms_profile.py
speech_band.py          master_audio.py          qc_short.py
collect_qc.py           contact_sheet.py         review_adjacent.py
transcribe_chunked.py   evidence.py              cropgeom.py
build_background.py     bootstrap_project.py
```

## Rights are a gate, not a disclaimer

`references/source-rights-and-research.md` defines what counts as an authorized source and
what does not. The build **fails** on unknown provenance, on an unresolved copyright risk
represented as safe, and on disguised ownership marks.

Being publicly viewable, downloadable, credited, transformed, short, or already on YouTube
does not by itself grant reuse rights. Fair use is not treated as guaranteed clearance.

## Run isolation

One run directory per voiceover, named for the agent that built it. A run never reads,
copies, or infers timings from another agent's run. This exists because cross-run
contamination produced confidently wrong output more than once.

## What is yours to change

The locked format in `references/locked-format.md` is **one worked example** — a specific
1080x1920 layout with a brand row, caption band, and progress rail. The template ships with
`BRAND` as a placeholder wordmark. Change the layout, the type, the colors, the safe areas.

What should not change is the gate structure. The format is taste; the gates are correctness.

`scripts/build_visual_map.template.py` likewise contains a filled-in example shot map so the
data shape is unambiguous. Replace it with yours.

## Layout

```
SKILL.md                     the agent contract — read this first
references/
  agent-runbook.md           step-by-step execution
  locked-format.md           the reference 1080x1920 layout
  qc-gates.md                the nine gates, in full
  semantic-scene-mapping.md  how shots are matched to meaning
  source-rights-and-research.md   sourcing rules and the rights gate
scripts/                     the QC and build toolkit
assets/remotion-template/    Remotion project the renders are built from
agents/openai.yaml           agent manifest
```

## Requirements

Python 3.11+, Node 20+, `ffmpeg` and `ffprobe` on PATH, and a Remotion-capable environment
for the render step. The runbook lists the exact codec and filter checks the pipeline
expects to find available.

## License

MIT — see [LICENSE](LICENSE).
