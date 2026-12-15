# Agent Runbook

How to run this skill from each host. The pipeline is plain Python + FFmpeg +
Node, so the differences are environment and model selection, not method.

The user's expected interaction is always the same: they attach a voiceover,
name the skill, and get `out/final.mp4` first and `out/final_v2_music.mp4`
second. Anything that makes them explain the topic, pick footage, or wait for
both files before seeing one is a failure of this skill, not of the request.

## What the model actually has to do

Shell work is the small half. The expensive half is judgement:

- reading 40-80 contact-sheet tiles and recognising which two-second window shows
  the exact named character performing the exact named action;
- noticing that two cuts eight seconds apart are the same shot to a viewer even
  though their timestamps differ;
- spotting a health bar surviving a crop, in a thumbnail, at 340 px wide;
- deciding that a narration line overstates the game and choosing an honest
  visual instead of a flattering one.

All four need vision plus strong reasoning. A fast-tier model will produce a
video that passes every automated gate and is still wrong, because the gates
check that footage is *unique and clean*, not that it is *true*.

## Claude Code — reference implementation

- Model: `claude-opus-5`. Effort high; raise to max for phases 3-6.
- Reads JPEG contact sheets natively; this is what makes indexing fast.
- Use the Bash tool for the scripts and background long renders rather than
  blocking on them.
- Fast mode is fine for the shell-heavy phases, but do the shot matching with
  full reasoning.

## Codex CLI / Codex Desktop

- Model: the strongest available GPT-5.x Codex model.
- `reasoning_effort: high` for the run; `xhigh` for phases 3-6.
- Use the workspace dependency locator to find the bundled Python before
  assuming a system interpreter.
- Codex ships a restricted FFmpeg for the Remotion compositor. It is missing
  filters this pipeline needs. Resolve a full FFmpeg in this order: an explicitly
  configured stable path, system `PATH`/WinGet link, `imageio-ffmpeg`, then
  project tools - and verify `libx264`, `boxblur`, `eq`, `alimiter` and
  `loudnorm` before generating media.
- If sandbox policy denies a discovered executable, request the minimum scoped
  approval once. If refused, stop at preflight and name the exact command.

## Antigravity

- Model: the strongest available Gemini 3 Pro tier, high thinking.
- Image reading must be enabled. If the agent cannot open
  `work/index/*.jpg`, stop - phases 5 and 6 cannot be done blind, and skipping
  them produces exactly the "looks fine, shows the wrong boss" failure.
- Confirm the browser/preview surface is not being used to fetch footage;
  sourcing goes through `yt-dlp` so provenance and hashes land in the manifest.

## Any other agent

Requirements, not preferences: a shell, Python 3.11+ with `numpy`, `scipy`,
`opencv-python` and `faster-whisper`, Node 18+, a full FFmpeg, `yt-dlp`, and a
model that can look at an image and reason about it at length.

## Cost and time shape

Roughly, on a normal desktop, for a 60-90 s voiceover:

| Phase | Dominant cost |
|---|---|
| chunked ASR, large-v3 on CPU | ~30-40 min wall clock, no model tokens |
| footage download | bandwidth; 4K60 sources run 1-3 GB each |
| indexing | model vision tokens - the single largest model cost |
| precompose | CPU encode, ~1 min per 10 s of finished video |
| Remotion render | ~1 render per 9-10 min at 60 fps, twice |

Start the ASR first and do research while it runs. Start downloads before you
finish the beat ledger. Nothing after phase 6 is parallelisable.

## Handoff between agents

Do not. Each run directory belongs to one agent, named in its slug. The user runs
several agents on the same voiceover on purpose and compares the results; reading
another run's scene map destroys the only thing that comparison measures. If the
user explicitly asks for a comparison in the current request, that is the one
exception, and say plainly what you looked at.
