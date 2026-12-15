# Seedance 2.5 + MiniMax H3 Prompt Toolkit

[简体中文](README.md) · English

**Seedance 2.5 & MiniMax H3 Prompt Toolkit** — Agent Skills, storyboards, prompt compilers and real examples for AI video creators.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Content: CC BY 4.0](https://img.shields.io/badge/content-CC%20BY%204.0-lightgrey.svg)](LICENSE-CONTENT)
[![Python: 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)
[![Tests: 80 passed](https://img.shields.io/badge/tests-80%20passed-brightgreen.svg)](tests/)

## What this is

This repository is a neutral, open-source **AI video director** layer for agents that write **AI video prompts**. It is **NOT** an official ByteDance or MiniMax product, **NOT** an SDK, and **NOT** a model hosting service — it contains no model weights, no API keys, and no vendor code. What it ships: two **Agent Skills** (one for **Seedance 2.5**, one for **MiniMax H3**), a unified `VideoProjectSpec` protocol with JSON Schemas, per-model **prompt compilers** for **Text to Video** and **Image to Video** (plus extension, editing and reference modes), a sourced capability registry with evidence levels, and 12 validated original examples with storyboards. Every capability claim carries a source URL and a check date; third-party claims are never presented as official.

## Quickstart

Install the two agent skills, then optionally install the compiler package. The skills work in **Codex**, **Claude Code**, **Cursor**, and any agent that can read local files.

### Codex

```bash
git clone https://github.com/xxjrq/seedance-minimax-prompts.git
cd seedance-minimax-prompts
mkdir -p ~/.codex/skills
cp -r skills/seedance-2.5 skills/minimax-h3 ~/.codex/skills/
pip install -e ".[dev]"   # optional: compilers + validators + tests
```

### Claude Code

```bash
git clone https://github.com/xxjrq/seedance-minimax-prompts.git
cd seedance-minimax-prompts
mkdir -p ~/.claude/skills
cp -r skills/seedance-2.5 skills/minimax-h3 ~/.claude/skills/
pip install -e ".[dev]"   # optional: compilers + validators + tests
```

### Cursor

```bash
git clone https://github.com/xxjrq/seedance-minimax-prompts.git
cd seedance-minimax-prompts
mkdir -p .cursor/skills
cp -r skills/seedance-2.5 skills/minimax-h3 .cursor/skills/
pip install -e ".[dev]"   # optional: compilers + validators + tests
```

Then ask your agent for a video: *"Write a Seedance 2.5 prompt for a 24-second product launch"* or *"Compile a MiniMax H3 Ref2VA prompt for this product clip"*. The skill loads the grammar, the compiler validates the spec, and you get a provider-ready prompt.

## Two original examples

Every example in `examples/` is a pair: a `spec.yaml` (the unified `VideoProjectSpec`) and a `prompt.txt` (the compiled, model-specific prompt). Here are two of the twelve, verbatim.

### Seedance 2.5 — product launch (image-to-video)

Input spec, condensed from [`examples/seedance-2.5/01-product-launch/spec.yaml`](examples/seedance-2.5/01-product-launch/spec.yaml):

```yaml
spec_version: "1.0"
project_goal: "Make a viewer want to buy the Aurora desk lamp by showing its touch-activated LED ring turning on."
model: seedance-2.5
mode: image-to-video
duration_seconds: 24
aspect_ratio: "9:16"
subject: "Aurora, a matte-black desk lamp with a warm LED ring"
scene: {setting: "a dark oak study desk in a quiet room at night", lighting: "low ambient light with a warm accent glow from the lamp ring", mood: "premium, calm, focused"}
action: "0-6s the lamp sits switched off on the desk with its ring dark; 6-12s a hand reaches in and taps the touch sensor; 12-18s the LED ring brightens from 20% to full warm white; 18-24s light spills across the desk and the lamp gently rotates toward the camera"
camera: {movement: "slow dolly-in from medium shot to close-up", angle: "slightly low angle at eye level on the lamp", lens: "shallow depth of field with soft bokeh on the bookshelf behind"}
audio: {dialogue: "no dialogue", ambient: "quiet room tone, a soft click on the sensor tap, then a faint electronic hum", music: "minimal ambient pad, swelling slightly as the lamp reaches full brightness"}
references:
  images:
    - {id: "lamp-first-frame", path: "assets/aurora-lamp-off.png", role: "first frame"}
evidence: {evidence_level: "official-doc", checked_at: "2026-08-19", source_url: "https://seed.bytedance.com/en/seedance2_5"}
```

Compiled prompt, verbatim from [`prompt.txt`](examples/seedance-2.5/01-product-launch/prompt.txt):

```text
A 24-second cinematic video in 9:16 format, generated from the provided reference image(s).
Subject: Aurora, a matte-black desk lamp with a warm LED ring.
Scene: a dark oak study desk in a quiet room at night. lighting: low ambient light with a warm accent glow from the lamp ring. mood: premium, calm, focused.
Action: 0-6s the lamp sits switched off on the desk with its ring dark; 6-12s a hand reaches in and taps the touch sensor; 12-18s the LED ring brightens from 20% to full warm white; 18-24s light spills across the desk and the lamp gently rotates toward the camera.
Camera: slow dolly-in from medium shot to close-up. slightly low angle at eye level on the lamp. shallow depth of field with soft bokeh on the bookshelf behind. medium shot opening, close-up ending.
Performance: the hand moves slowly and deliberately, pausing before the tap. the lamp stays centered; the hand enters from the right edge.
Audio: Dialogue: no dialogue. Ambient: quiet room tone, a soft click on the sensor tap, then a faint electronic hum. Music: minimal ambient pad, swelling slightly as the lamp reaches full brightness.
Continuity: the same Aurora lamp in every frame, the same camera height and warm palette throughout.
Constraints: preserve the same Aurora lamp body; preserve the same desk; preserve the warm color palette; no text overlays; no captions; no watermarks.
Reference roles: Image 1 = first frame.
```

### MiniMax H3 — Ref2VA product clip with multi-reference input

Input spec, condensed from [`examples/minimax-h3/05-ref2va-product-multi-ref/spec.yaml`](examples/minimax-h3/05-ref2va-product-multi-ref/spec.yaml):

```yaml
spec_version: "1.0"
project_goal: "Show a matte-black desk lamp turning on, combining product stills, a motion reference, and a hum track into one short product clip."
model: "minimax-h3"
mode: "ref2va"
duration_seconds: 6
aspect_ratio: "1:1"
subject: "a matte-black desk lamp with a warm LED ring"
references:
  images:
    - {id: "lamp-front", path: "assets/lamp-front.png", role: "subject"}
    - {id: "lamp-detail", path: "assets/lamp-detail.png", role: "style"}
  videos:
    - {id: "lamp-motion", path: "assets/lamp-motion.mp4", role: "motion reference"}
  audio:
    - {id: "lamp-hum", path: "assets/lamp-hum.mp3", role: "soundtrack"}
constraints:
  preserve: ["the matte-black finish", "the warm LED ring"]
  forbidden: ["no brand logos", "no text overlays"]
evidence: {evidence_level: "official-doc", checked_at: "2026-08-19", source_url: "https://github.com/MiniMax-AI/MiniMax-H3"}
```

Compiled prompt, verbatim from [`prompt.txt`](examples/minimax-h3/05-ref2va-product-multi-ref/prompt.txt):

```text
subject_definitions:
<Subject 1> is the visual content referenced from the provided image (asset lamp-front, role: subject), guiding the appearance and style of the target video.
<Subject 2> is the visual content referenced from the provided image (asset lamp-detail, role: style), guiding the appearance and style of the target video.
<Video 1> is the reference video (asset lamp-motion, role: motion-reference), providing motion, camera, and temporal structure for the target video.
<Audio 1> is the reference audio (asset lamp-hum, role: soundtrack), providing the audible layer for the target video.

summary:
[reference generation + audio reuse] The target video shows a matte-black desk lamp with a warm LED ring in a home office at night with a tidy oak desk, lit by low ambient light with a warm accent glow, with a calm mood.

retention_analysis:
<Subject 1> (appears in [Shot 1]): fully_preserved - the referenced appearance and style are retained in the target video.
<Subject 2> (appears in [Shot 1]): fully_preserved - the referenced appearance and style are retained in the target video.
<Video 1> (motion and structure): weak_reference - the target video follows the reference video's motion and pacing without copying its frames.
<Audio 1>: reference - the target video references the audio's character without copying the original signal.

detailed_description:
The target video is in a realistic, cinematic style with natural lighting and a coherent color palette.
[Shot 1] a home office at night with a tidy oak desk, lit by low ambient light with a warm accent glow, with a calm mood. a matte-black desk lamp with a warm LED ring. a hand taps the touch sensor, the lamp brightens from dim to full, and the light ring casts a soft halo on the desk. The camera arcs slowly around the lamp at eye level with a 50mm lens in a close-up. <Subject 1> and <Subject 2> appear as the referenced visual content.
Continuity must preserve: the matte-black finish; the warm LED ring.
Forbidden: no brand logos; no text overlays.

overall_soundscape: a soft click, then a faint electrical hum.

non_diegetic_music: a minimal ambient pad.
```

## Capability comparison

Every cell is sourced from the official page/repo listed, checked **2026-08-19**. Nothing here is a third-party claim.

| Capability | Seedance 2.5 (ByteDance) | MiniMax H3 (Hailuo) |
| --- | --- | --- |
| Duration | Up to **30 s** per single generation; can be **extended twice** (each extension its own generation) — [official page](https://seed.bytedance.com/en/seedance2_5), checked 2026-08-19 | **4–15 s** hard limit, open weights and API alike — [official repo](https://github.com/MiniMax-AI/MiniMax-H3), checked 2026-08-19 |
| Aspect ratios | **Not officially stated** — official page, checked 2026-08-19 | **21:9, 16:9, 4:3, 1:1, 3:4, 9:16** (and others) — official repo, checked 2026-08-19 |
| Audio | **Audio-video joint generation** (video and audio in one generation) — official page, checked 2026-08-19 | **Native 32 kHz stereo audio** generated together with video — official repo, checked 2026-08-19 |
| Reference modes | **Reference understanding** (intention, framing, cinematic language, beyond motion transfer) + **precise reference control** with image/video references — official page, checked 2026-08-19 | **FL2VA**: 0/1/2 keyframe images (text-to-video, first-frame, last-frame, first-and-last-frame); **Ref2VA**: up to **9 images, 3 videos, 3 audio, 12 files total** — official repo, checked 2026-08-19 |
| Local / open vs API | **Official product page only**; no local weights published — official page, checked 2026-08-19 | **H3-Base open weights output 768p locally**; **2K requires the official API** (H3-Context-IR and H3-Regenerate-2K are not open-sourced) — official repo + [API docs](https://platform.minimax.io/docs/api-reference/video-generation-v2-create), checked 2026-08-19 |
| First / last frame | **Not officially stated** (community practice only) — official page, checked 2026-08-19 | **First-frame, last-frame, first-and-last-frame** modes (FL2VA) — official repo, checked 2026-08-19 |
| Extension | **Up to 2 extensions** per generation — official page, checked 2026-08-19 | **None** — official repo, checked 2026-08-19 |
| Surface | Dreamina, Volcano Engine Ark (product surfaces) — official page, checked 2026-08-19 | MiniMax Hailuo, MiniMax Open Platform API — official repo + API docs, checked 2026-08-19 |

Additional official H3 specs: 24 FPS output, 11 stable dialogue languages (Arabic, Chinese, English, French, German, Italian, Japanese, Korean, Portuguese, Russian, Spanish), BF16 CFG-distilled checkpoints, full-attention inference in the initial release. Seedance 2.5 additionally lists video editing, white-model control, green-screen editing, professional camera movement and performance blocking on its official page. Resolution, frame rate and output format are **not** stated on the Seedance 2.5 official page and are therefore not claimed here.

## Repository layout

```text
seedance-minimax-prompts/
├── README.md                  # 中文主入口
├── README.en.md               # English documentation
├── llms.txt                   # LLM-oriented index of the repo
├── SKILL.md                   # top-level router skill (seedance-minimax-prompts)
├── CONTRIBUTING.md            # how to add examples and update facts
├── SECURITY.md                # security policy
├── CHANGELOG.md               # release history
├── LICENSE                    # MIT — code, schemas, scripts
├── LICENSE-CONTENT            # CC BY 4.0 — docs, examples, storyboards
├── NOTICE.md                  # third-party attribution and non-redistribution policy
├── THIRD_PARTY_SOURCES.md     # reviewed third-party repos and their claims
├── schemas/                   # JSON Schemas: video-project, shot-plan, reference-manifest, generation-request
├── models/                    # per-model capability.yaml, constraints.yaml, prompt-grammar.md
├── sources/                   # official-sources.yaml + third-party-providers.yaml (verified_at dated)
├── src/ai_video_director/     # router.py, validators.py, source_registry.py, compilers/
├── skills/                    # seedance-2.5/ and minimax-h3/ agent skills
├── examples/                  # 12 golden examples (6 per model): spec.yaml + prompt.txt
├── evals/                     # eval cases and expected outputs
├── tests/                     # pytest suite (80 tests)
└── docs/                      # architecture.md, license-audit.md
```

## Prompt compilers

One unified protocol, one compiler per model. The compile contract is:

```text
VideoProjectSpec (schemas/video-project.schema.json)
  → validate_spec()            schema + per-model hard constraints
  → route()                    pick compiler by spec["model"]
  → model-specific compile()   Seedance 2.5 or MiniMax H3 prompt grammar
  → validate_generation_request()  schema + per-model constraints again
  → GenerationRequest          provider-ready output
```

- `schemas/video-project.schema.json` is the single model-agnostic input: `project_goal`, `model`, `mode`, `duration_seconds`, `aspect_ratio`, `subject`, `scene`, `action`, `camera`, `audio`, `references`, `constraints`, `evidence`.
- Compilers live in `src/ai_video_director/compilers/` — `seedance_25.py` (text-to-video, image-to-video, video-extension, video-edit) and `minimax_h3.py` (text-to-video, first-frame, last-frame, first-last-frame, ref2va).
- There is no CLI; use `route()` directly:

```python
from ai_video_director.router import route

request = route(spec)          # spec: dict conforming to video-project.schema.json
print(request["prompt"])       # model-specific, grammar-compliant prompt
```

Constraint violations raise `ai_video_director.validators.ValidationError` with an actionable message — nothing is silently clamped or rounded. Model capabilities are never inherited across models: a Seedance mode or limit is never assumed valid for MiniMax H3 or vice versa.

## Validation & evidence philosophy

Every dynamic fact in this repo carries an evidence block: `evidence_level` (`official-doc` / `official-demo` / `third-party` / `unverified`), `checked_at` (ISO date), and `source_url`. Capability files also record a `surface` (`official-web` / `official-api` / `local-model`) so readers know exactly where a fact came from.

- Official and third-party data never mix. Third-party provider parameters live in `provider` blocks and in `sources/third-party-providers.yaml`; they never appear in official capability files.
- Claims that appear only in third-party wrappers — native 4K Seedance, 72 API routes, relaxed moderation, pricing, endpoints, a "complete local open-source H3 2K pipeline", an "official SDK" — are **never** presented as official. See [THIRD_PARTY_SOURCES.md](THIRD_PARTY_SOURCES.md) for the full registry and [docs/license-audit.md](docs/license-audit.md) for the licensing verdict.
- Sources are re-checked on a schedule; `source_registry.check_recency()` flags entries whose `verified_at` is missing or stale.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) — how to add a golden example (spec must validate, prompt must round-trip), how to update capability facts (always bump `checked_at` and keep `source_url`), and the PR checklist.

## License

- **Code, schemas and scripts**: MIT — see [LICENSE](LICENSE).
- **Documentation, prompt examples and storyboards**: CC BY 4.0 — see [LICENSE-CONTENT](LICENSE-CONTENT).
- Third-party attribution and the no-redistribution policy: see [NOTICE](NOTICE.md).

This project is not affiliated with, endorsed by, or a product of ByteDance or MiniMax. MiniMax H3 materials are subject to the MiniMax Community License; this repo copies no MiniMax source code, weights, or license-restricted content.

## Related

- ByteDance Seedance 2.5 official product page — <https://seed.bytedance.com/en/seedance2_5>
- MiniMax H3 official repository — <https://github.com/MiniMax-AI/MiniMax-H3>
- MiniMax H3 Community License Agreement — <https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/LICENSE>
- MiniMax Open Platform API docs (video generation) — <https://platform.minimax.io/docs/api-reference/video-generation-v2-create>
