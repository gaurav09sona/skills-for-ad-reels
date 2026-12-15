# produce-project-video

**Screen recording in, publishable promo out — every approval bound to the hash of what was actually reviewed.**

[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](./LICENSE) [![Node ≥ 20](https://img.shields.io/badge/node-%E2%89%A5%2020-339933?logo=node.js&logoColor=white)](#install) [![Requires ffmpeg](https://img.shields.io/badge/requires-ffmpeg%20%2B%20ffprobe-007808)](#install) [![Engine: HyperFrames](https://img.shields.io/badge/engine-hyperframes%400.7.107-6f42c1)](https://www.npmjs.com/package/hyperframes)

An **agent skill**: any coding agent that can read [`SKILL.md`](./SKILL.md)
and run scripts — Claude Code, Codex, Cursor — turns an **authorized product
screen recording** plus a **structured brief** into a publishable video
delivery package: social promos, launch teasers, feature updates, tutorials.
Free and vendor-neutral; rendering and QC run locally with Node + ffmpeg,
with no hosted video service required. Honest by construction: nothing ships
that the footage and the approved claims cannot back.

## Two products, two brands, one pipeline

Two showcase promos were produced by this pipeline — same schemas, same
scripts. Each product supplied its own authorized recording, manifest, edit
plan, audio plan, and review trail.

### IdeaSense — 16:9 showcase

https://github.com/user-attachments/assets/3508c9f1-ac30-46b7-a0df-ff69dba7ab9c

Narration only, cool dark brand extracted from the product's own theme
file. Privacy masks and a cropped derivative source, exactly as the
preflight gate demanded.

### Route — 4:5 vertical social cut

https://github.com/user-attachments/assets/7d5a61ca-e6e2-4802-81ab-55e4e268ba3a

Narration over a Pixabay-licensed piano bed with automated ducking,
mastered to −16 LUFS. Warm paper-and-ink brand from the same token schema.

## Why this exists

A language model left alone will flatter your product, invent claims, guess
your brand, and publish confidently. This pipeline is the opposite bet:

> **Every deterministic step is a script. Every judgment stays with a human
> or an accountable agent step. Every approval binds to the hash of what
> was actually reviewed.**

## How it works

Draft-first: the pipeline targets a silent rough cut in about 30 minutes and
reviews it **before** anything expensive happens. Six gate approvals,
experienced as four review surfaces. Nothing auto-passes.

```mermaid
flowchart TD
    IN(["authorized recording + structured brief"])
    S1["<b>Surface 1 — Preflight</b><br/>interview · authorization · source-quality check · privacy scan"]
    CUT["<b>Silent rough cut</b><br/>3-pass frame selection · every clip verified · EDL bound to source MD5"]
    S2["<b>Surface 2 — Refine on the draft</b><br/>script · voice/music when used · audio plan"]
    S3["<b>Surface 3 — Preview</b><br/>low-res render per output policy"]
    S4["<b>Surface 4 — Final + QC</b><br/>per-output render · audio mastering when used · QC verdicts"]
    OUT(["delivery package + hash-bound review record"])

    IN --> S1
    S1 -->|MANIFEST_CONFIRMED · ASSETS_APPROVED| CUT
    CUT -->|silent draft reviewed on screen| S2
    S2 -->|SCRIPT_APPROVED · VOICE_APPROVED or NOT_APPLICABLE| S3
    S3 -->|PREVIEW_APPROVED| S4
    S4 -->|RENDERED · QC_PASSED · HUMAN_ACCEPTED| OUT
```

| Surface | What gets reviewed | Gate / state reached |
|---|---|---|
| **1 · Preflight** | One-screen interview, recording authorization, source-quality check, privacy scan, the project manifest | `MANIFEST_CONFIRMED` · `ASSETS_APPROVED` |
| *Silent rough cut* | *Target: ~30 minutes; three contact-sheet passes, every clip frame-verified against its label, EDL bound to the recording's MD5* | *`DRAFT_CUT`* |
| **2 · Refine** | Script and on-screen copy; voice audition, music rights and audio plan when used | `SCRIPT_APPROVED` · `VOICE_APPROVED` or `NOT_APPLICABLE` |
| **3 · Preview** | Low-resolution render per output policy | `PREVIEW_APPROVED` |
| **4 · Final + QC** | Every declared output at its own geometry; audio mastered to its declared target when present; machine QC | `RENDERED` · `QC_PASSED` · `HUMAN_ACCEPTED` |

### The guarantees

- **Privacy scan before any render.** The first draft is already a leakable
  artifact, so recordings are scanned for credentials, personal data and
  in-app identifiers first. Mask regions ride in the edit plan in
  normalized coordinates — they survive any output geometry.
- **Claims constraints.** Narration, captions and on-screen copy may only
  assert what is in the manifest's `approved_claims` or directly visible in
  footage; `prohibited_claims` are hard blocks enforced at review.
- **Hash-bound approvals.** EDLs bind to the recording's MD5; music rights
  bind to the audio file's bytes; every approval binds to the hash of the
  artifact shown. A changed file invalidates its stale approvals instead of
  silently inheriting them.
- **QC with three verdicts.** Every final output render is checked against what the
  manifest declared — duration, geometry, fps, codec, audio-stream policy,
  loudness, budgets — and the verdict is `PASS`, `FAIL`, or `INCOMPLETE`
  (could not be judged, which is not a pass). Exit codes are convenience;
  `qc-report.json` is the evidence.
- **Determinism receipts.** Repeat renders claimed equivalent must pass a
  real equivalence check: audio streams hash byte-exact, video is judged
  per frame with PSNR/SSIM thresholds — never a whole-file MD5, because
  video streams are not byte-stable.

## Install

Requirements: Node.js 20+, `ffmpeg` and `ffprobe` on `PATH`.

```sh
git clone https://github.com/lupanpan1030/produce-project-video.git
cd produce-project-video
npm install
npm run validate   # schemas compile, worked examples hold
npm run smoke      # end-to-end confidence pass (media-bound checks skip
                   # without the reference recordings, which are not shipped)
```

## Quick start

The skill is driven by a coding agent — Claude Code, Codex, Cursor, or any
tool that can read a file and run commands:

1. Open this repository in your agent.
2. Ask for a video and point it at the skill, e.g.:
   *"Read SKILL.md, then make a LinkedIn promo from
   `~/recordings/my-app-demo.mov`."*
3. The agent runs the preflight interview (story, platform, duration,
   language, subtitle policy, privacy masks), writes the project manifest,
   and walks the draft-first pipeline with you at each gate.

The scripts are also usable directly:

| Command | Does |
|---|---|
| `npm run probe -- <media>` | every deterministic fact about a file, plus the binding MD5 |
| `npm run edl -- proxy\|sheets\|frame\|extract` | proxy, contact-sheet passes, timestamped frames, EDL→subclips |
| `npm run draft -- --manifest --edl --out` | silent draft cut, rendered and self-verified |
| `npm run final -- --manifest --edl --audio-plan --output-id --out` | narrated, ducked, loudness-mastered render per output, QC'd on the way out |
| `npm run qc -- check\|determinism` | per-output QC and render-to-render equivalence |
| `npm run validate` / `npm run smoke` | contracts hold / cheap end-to-end confidence pass |

## Repository layout

| Path | Contents |
|---|---|
| [`SKILL.md`](./SKILL.md) | the skill itself — the document an agent reads to drive the pipeline |
| [`schema/`](./schema) | file contracts (JSON Schema, draft 2020-12) with worked examples from a real, shipped promo |
| [`scripts/`](./scripts) | the deterministic toolchain: probe, EDL tools, draft and final renderers, QC, smoke |
| [`references/`](./references) | editorial grammars, platform presets, the QC checklist |

## What's not automated yet

Stated plainly rather than implied otherwise (see `SKILL.md` for detail):

- **TTS.** Narration audio is produced outside this skill and referenced by
  the audio plan.
- **Subtitles.** No burned-in or sidecar subtitles are produced yet;
  `render-final` refuses an output declaring `subtitles` other than `none`.
  Per-output caption language selection is also manual (`--caption-lang`,
  one flag per invocation).
- **Grammars other than hybrid.** `render-final` implements only
  `story.style: hybrid` and refuses `recording-cut` / `designed-scenes`
  rather than silently rendering hybrid instead.
- **Per-beat punch-ins.** The fixed drift zoom is the only automated
  motion; region zooms that make dense UI readable at feed scale are
  composed by hand.

## Model tier notes

Honest expectations, from running the pipeline against real recordings:

- **Pipeline operation** (probe, validate, render, QC) is deterministic
  scripting — any model that can follow `SKILL.md` and run commands can
  drive it.
- **Fully automatic clip selection** benefits from a top-tier model. With a
  lower-tier model the process completes, but selections tend toward a
  "slideshow" feel — safe still holds rather than the moments that carry
  the story.
- **Human coarse marks lower the bar considerably.** A handful of rough
  region marks ("the good part is around 8–10 minutes") lets a smaller
  model select competently; the validated selection procedure was designed
  around exactly this human-guided mode.

## Engine and acknowledgements

- Rendering: [HyperFrames](https://www.npmjs.com/package/hyperframes)
  (Apache-2.0), pinned and fetched at render time via
  `npx hyperframes@0.7.107` — adopted after an engine kill test and a
  frame-level parity rebuild of a shipped promo. GSAP is vendored into each
  composition; final renders vendor font files when the manifest pins them.
- Media plumbing: ffmpeg / ffprobe.
- Animation: [GSAP](https://gsap.com) (vendored into compositions at render
  time, under its own free standard license).
- Validation: [Ajv](https://ajv.js.org) (MIT).

## License

MIT — see [LICENSE](./LICENSE).
