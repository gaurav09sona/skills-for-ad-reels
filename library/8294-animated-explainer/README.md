# Animated Explainer

An agent skill that turns a topic into an original, vector-style 2D animated explainer film — script,
shot plan, characters, layered worlds, narration, deterministic animation, audits, and a 1080p60 MP4.

Built for agents that can read a `SKILL.md` and run code: OpenCode, Claude Code, Codex, Cursor, and
any compatible harness.

```text
one topic -> research -> script -> storyboard -> narration -> art -> animation -> audits -> MP4
```

The visual target is the density, color language, and character acting of a high-end YouTube
explainer, without copying any studio's characters, logos, or shots.

![Starter film with player chrome](docs/preview.jpg)

## Why this skill

- **Parameterized.** `film.config.json` holds topic, mode, duration, style preset, palette, cast,
  camera energy, transitions, typography, captions, voice, music, creative dials, and budget. A
  re-run matrix tells the agent exactly what to rebuild after each change.
- **Gated.** Script and storyboard are approved before any asset spend. No silent generation.
- **Voiceover-first.** The recorded read is the master clock; scenes conform to it instead of
  guessing durations.
- **Layered.** Background, midground, foreground, and rigged characters. No flattened image pans.
- **Deterministic.** Every frame is `seek(t)`, so renders are resumable, reproducible, and auditable.
- **Audited.** Beat coverage, dead zones, text/character collisions, and VO sync are checked before
  the mix, not after the export.
- **Open and local.** Bring your own image model and TTS. Nothing is locked to a vendor.

## Install

### OpenCode / skills.sh

```bash
npx skills add Tajwarbot/animated-explainer-skill
```

Or clone into your skills directory:

```bash
git clone https://github.com/Tajwarbot/animated-explainer-skill
cp -R animated-explainer-skill ~/.agents/skills/animated-explainer
```

Windows PowerShell:

```powershell
git clone https://github.com/Tajwarbot/animated-explainer-skill
Copy-Item -Recurse animated-explainer-skill "$env:USERPROFILE\.agents\skills\animated-explainer"
```

Claude Code:

```bash
cp -R animated-explainer-skill ~/.claude/skills/animated-explainer
```

## Use

Ask for a film:

```text
Make a 60-second animated explainer about why the night sky is dark.
```

The skill asks five questions first — topic, format, image model, voice, and permissions — then
presents the research, script, and timestamped shot plan for approval. After approval it locks
narration, generates art, builds the timeline, runs the audits, and renders.

You can override any parameter in the request:

```text
... --duration 90 --style laboratory --dials creativity:high,motion:high --captions sidecar
```

## What is inside

```text
SKILL.md                     entry point, gates, workflow
references/
  parameters.md              config schema, style presets, re-run matrix
  reference-analysis.md      frame-by-frame reference study
  script-storyboard.md       research, retention rules, shot plan
  art-direction.md           palette, characters, anchor, prompts
  assets-rigging.md          chroma cutout, rigs, sprite QC
  motion-engine.md           seek contract, camera, capture
  motion-library.md          named moves with recipes
  pacing-retention.md        coverage, dead zones, overlap audits
  audio.md                   VO-first timing, mix, captions
  render-qc.md               smoke test, encoding, QC
  production-ops.md          state, prompts, costs, resume
assets/
  film.config.example.json
  shotplan.example.json
  timeline-starter/          working film + player + renderer
scripts/
  chroma_cutout.py
  audit_timeline.mjs
  overlap_audit.js
docs/
  method.md                  the end-to-end method for humans
  research.md                comparable skills and what was adopted
```

## Requirements

- Python 3 with `opencv-python` and `numpy` for sprite cutouts
- Node 18+ for the renderer
- `ffmpeg` with libx264
- Chromium, Chrome, or Edge for capture
- An image model and a TTS service you are allowed to use

The skill probes the environment and reports what is missing instead of pretending it can render.

## Try the starter

```bash
cd assets/timeline-starter
python -m http.server 8080
# open http://localhost:8080/
```

It is a complete 8-second vector scene with a character rig, layered world, camera, player, audit
boxes, and a Playwright/ffmpeg renderer. Replace the draw functions with your assets.

## Design principles

1. Original art, original characters, original compositions.
2. Facts before drama; every claim has sources.
3. Illustration over decoration; every object serves the explanation.
4. Motion with weight: anticipation, squash, overshoot, follow-through, stagger.
5. One dominant color per scene, shifted only when the story shifts.
6. Text in code, never baked into generated images.
7. Fix defects at the stage that caused them.

## License

MIT. See [LICENSE](LICENSE).

The method adopts publicly documented practices from several MIT-licensed explainer skills; see
[docs/research.md](docs/research.md) for sources and attribution. No code or artwork is copied from
them.
