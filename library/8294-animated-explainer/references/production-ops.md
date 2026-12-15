# Production operations

The film is a project, not a chat. Every stage reads and writes files so it can resume, be quoted,
and be reviewed without redoing paid work.

## State

`state.json` is the single source of truth for progress.

```json
{
  "project": "why-the-night-sky-is-dark",
  "phase": 6,
  "gates": { "script": true, "narration": true, "spend": true, "render": false },
  "approved_at": { "script": "2026-11-07T18:20:00Z", "narration": "2026-11-07T19:02:00Z" },
  "locks": {
    "style_anchor": "art/style/anchor.png",
    "character_sheet": "art/style/characters/guide-sheet.png",
    "vo_total_s": 58.4
  },
  "scenes": [
    { "id": 1, "status": "rendered", "frames": 240, "audit": "clean" },
    { "id": 2, "status": "animating", "frames": 0, "audit": "pending" }
  ],
  "spend_usd": 3.42
}
```

Rules:

- Update state at every phase transition, not at the end.
- Never flip a gate without an explicit user message; record the message time.
- A lock, once set, changes only through a named re-run in the parameters matrix.
- If a run fails, leave state at the last completed step and say where it stopped.

## Prompts and reproducibility

`prompts.log` is append-only. One JSON object per line:

```json
{"id":"bg-s4-r2","scene":4,"kind":"background","model":"image-x","seed":8123,"path":"art/plates/bg-4.png","prompt":"...","status":"approved"}
```

Why: a model update or a re-roll can silently change the film. The log lets you regenerate one asset
and prove what changed. Include the style-anchor path in every prompt record.

## Cost control

`costs.md` tracks every paid call.

| Stage | Item | Units | Unit cost | Total |
| --- | --- | --- | --- | --- |
| images | plates | 7 | 0.10 | 0.70 |
| images | characters/props | 14 | 0.10 | 1.40 |
| voice | 1 take | 1 | 0.60 | 0.60 |
| video | none | 0 | 0 | 0 |

- Quote the estimate before the first paid call and before any scope increase.
- Set `budget_usd` in the config; stop and ask when the estimate would exceed it.
- Regenerating a single failed asset is not a scope increase. Regenerating a whole set is.
- If a model is unavailable or over budget, degrade gracefully: vector-only art, local TTS, no music.
  Say exactly what was degraded.

## Environment probe

Before promising a render, run and record:

```bash
python --version
python -c "import numpy, PIL; print('numpy', numpy.__version__)"
python -c "import cv2; print('cv2', cv2.__version__)"
ffmpeg -version | head -n 1
ffmpeg -encoders 2>/dev/null | grep libx264
node --version
npx playwright --version
```

Report what exists, what was installed, and what remains missing. Never claim a capability the probe
did not show.

## Parallel scene builds

When several scenes can be built independently:

1. Freeze the style sheet, palette, drawing helpers, and asset ids first.
2. Give every scene worker the same style contract and the same character references.
3. One worker per scene plus one for audio/music.
4. A reviewer who did not build a scene inspects stills of all scenes and names at most one scene to
   fix. One flagged fix per round prevents endless polish loops.
5. Assemble only after every scene passes its still check.
6. One failed worker must not fail the run; collect what finished and report the gap.

Order matters: never parallelize before the anchor and character sheet are approved, or the scenes
will diverge.

## Checkpoints

| Checkpoint | Save |
| --- | --- |
| after intake | `film.config.json`, `state.json` |
| after research | `research/claims.md` |
| after script approval | `script/script.md`, `script/shotplan.json` |
| after narration | `audio/vo.wav`, `script/timings.json`, locked `vo_total_s` |
| after assets | manifest, prompts, costs, approved sprite list |
| after animation | `timeline/`, `build/animatic.mp4` |
| after audits | `build/audit-*.json`, fixed list |
| after render | `out/final.mp4`, contact sheets, preview clips |

## Delivery report

Write `out/report.md`:

```markdown
# Delivery report
- Mode / duration / resolution / fps
- Engine and renderer versions
- Gates approved (with times)
- Facts: N claims, N sources, N caveats
- Assets: N plates, N sprites, N props
- Frames rendered: N (expected N)
- Audits: collisions 0, dead zones 0, dead phrases 0
- Loudness: -14.0 LUFS integrated, -1.2 dBTP
- Known defects: none / list
- Unverified: none / list
```

If anything is unverified, write it in the report rather than in a chat aside.
