# Complex Film Director — Universal Modular `SKILL.md` v1.0

[![Version](https://img.shields.io/badge/version-v1.0-blue.svg)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Open Source](https://img.shields.io/badge/Open%20Source-Yes-brightgreen.svg)](CONTRIBUTING.md)

A portable open-source skill for **Claude, ChatGPT, Gemini, Cursor, Grok, Copilot, and other AIs**.
> For the Indonesian version, see [README.md](README.md).

When uploaded, the AI will execute a **multi-phase intake**, build a **Production Bible**, obtain user approval, and then generate multi-shot film materials — from story intake, character design, screenplay, shot list, and visual prompts, all the way to post-production and delivery.

---

## Table of Contents

<!-- TOC_START -->

- [About This Repo](#about-this-repo)
- [File List](#file-list)
- [How to Use](#how-to-use)
- [What You Get](#what-you-get)
- [Design Goals](#design-goals)
- [Workflow A → G](#workflow-a-g)
- [Context Limits & AI Upload Strategy](#context-limits-ai-upload-strategy)
- [Troubleshooting](#troubleshooting)
- [Security](#security)
- [How to Contribute](#how-to-contribute)
- [Version](#version)
- [License](#license)

<!-- TOC_END -->
---

## About This Repo

**Complex Film Director** is an open-source, modular AI skill designed to assist filmmakers, creators, and developers in building films — from initial concept to final delivery — using generative AI.

This repository combines best practices from screenwriting, production design, cinematography, prompt engineering, post-production, and film distribution into a single structured workflow. Each module can be uploaded incrementally into your favorite AI chat, ensuring efficiency even if the model used has a low context limit.

Core principles of this repo:

- **Open by default**: ready to use, fork, and develop collaboratively.
- **Platform agnostic**: works in Claude, ChatGPT, Gemini, Cursor, Grok, Copilot, or local AI models.
- **Human-in-the-loop**: each phase requires user approval before proceeding.
- **Safety first**: generated content must be safe, respectful of cultures, and free of negative stereotypes.

## File List

| File | Function |
|------|----------|
| `SKILL.md` | Main entry point — workflow, commands, safety, and module map |
| `modules/01-story-intake.md` | Story exploration, logline, three-act structure (Batch A) |
| `modules/02-character-design.md` | Complete character design: fundamentals, model sheet, arc, expressions, demographics (Batch B) |
| `modules/03-environment-world.md` | Setting, locations, environment matching (Batch C) |
| `modules/04-pre-production.md` | Screenplay, storyboard, master shot list (Batch D–E) |
| `modules/05-production.md` | Cinematography, camera, lenses, lighting (Batch F) |
| `modules/06-post-production.md` | Editing, color grading, sound, music, delivery (Batch G) |
| `modules/07-prompt-bank.md` | Ready-to-use prompt bank: culture, adaptation, depth, production, audio, QC (Batch Any) |
| `modules/08-film-prompt-engineering.md` | Film prompt engineering techniques (image/video, seed, negative prompts) |
| `modules/09-ai-platform-guide.md` | AI platform guides: Claude, ChatGPT, Gemini, Midjourney, Sora, Runway, etc. |
| `modules/10-vfx-animation.md` | VFX and animation pipeline: particles, simulation, CGI, motion graphics |
| `modules/11-audio-music-scoring.md` | Audio design, music scoring, sound effects, voice/dialogue pipeline |
| `modules/12-budget-legal-distribution.md` | Budgeting, legal clearance, contracts, distribution & festival strategy |
| `modules/13-episodic-series.md` | Workflow for serial films, web series, anthology, multi-episode arcs |
| `modules/99-module-map.md` | Complete module map for quick reference |
| `templates/production-bible-template.md` | Ready-to-use Production Bible + screenplay + shot list template |
| `examples/hujan-di-desa-nenske-production-bible.md` | Complete ready-to-use Production Bible example |
| `PUBLISHING.md` | Checklist for publishing the repo to GitHub |
| `CONTRIBUTING.en.md` | English version of CONTRIBUTING.md |
| `RELEASE_NOTES.md` | v1.0 release notes for GitHub Releases |
| `SKILL.all-in-one.md` | Single-file version of SKILL.md + all modules for one-shot AI upload |
| `assets/banner.svg` | Vector banner for GitHub social preview |
| `assets/banner.png` | Ready-to-use PNG banner (1280×640) for GitHub social preview |
| `assets/README.md` | Instructions for exporting the banner to PNG |
| `references/` | Encyclopedic reference content: country database, cultural encyclopedia, depth systems, body design, specialized reference — load only when deep reference data is needed |
| `docs/` | GitHub Pages landing page — online documentation |

## How to Use

### Option 1: Single-File Upload (Easiest)

For a **one-click upload** experience, use the consolidated file:

1. Open **`SKILL.all-in-one.md`** in this repo.
2. Copy the entire contents (or download just that file).
3. Paste it into your AI chat (Gemini, Claude, or ChatGPT).
4. Type `/film` or `create a complex film`.

> **Best for**: Gemini 1.5 Pro/Flash, Claude 3.5 Sonnet, or any model with a large context window.
>
> **Note**: Internal links inside `SKILL.all-in-one.md` are shown as plain text (not clickable links) because the file is self-contained. The AI can still read the references.

### Option 2: Upload Modules Gradually

If your AI has a tight context limit, load modules as needed:

1. Clone or download this repo (or download the ZIP).
2. Read `modules/00-quickstart.md` for a 5-minute guide.
3. Upload / attach the files in the table above to your AI chat step by step.
4. Type one of the following commands:
   - `/film` or `create a complex film` — start the full workflow
   - `/story`, `/cast`, `/location`, `/script`, `/shoot`, `/edit`, `/prompts`
   - `/vfx`, `/audio`, `/budget`, `/series` — start optional modules
   - `/bible` — display the Production Bible template
5. Follow the intake Batch A → G.
6. Approve the Production Bible and every gate.
7. Retrieve final film materials.

### Download All Files at Once

**Using git:**

```bash
git clone https://github.com/wahyuibnu/Film-Generate.git
```

**Using ZIP:**

1. Open the repo on GitHub.
2. Click the green **Code** button → **Download ZIP**.
3. Extract the ZIP on your computer.
4. All module files are in the `modules/` folder.

### Online Documentation (GitHub Pages)

This repo includes a landing page at `docs/index.html`.

**To enable GitHub Pages:**

1. Open the repo on GitHub → **Settings** → **Pages**.
2. Under **Source**, select **Deploy from a branch**.
3. **Branch**: `main`, **folder**: `/docs`.
4. Click **Save**.
5. After a few minutes, the page will be live at:
   `https://wahyuibnu.github.io/Film-Generate/`

> **Note**: This is a static HTML/CSS page. No build tools required.

## What You Get

- **Production Bible** (story, characters, world, departments)
- **Sequence breakdown & screenplay**
- **Master shot list with continuity locks**
- **Visual / video prompts per shot**
- **Edit decision list, color grade, sound/music cues**
- **Delivery package per platform**

## Design Goals

- **Cross-platform** — not tied to a single AI vendor
- **Modular** — fits into the context limits of various AI models
- **Complete pipeline** — from story intake to delivery
- **Safe & inclusive** — integrated safety filters and cultural representation
- **Confirm before generate** — each phase requires user approval

## Workflow A → G

```
[BATCH A] Story & Universe
        ↓
[BATCH B] Character Roster & Design
        ↓
[BATCH C] Environment & World
        ↓
   [GATE 1] Production Bible Approval
        ↓
[BATCH D] Sequence & Screenplay
        ↓
[BATCH E] Master Shot List & Storyboard
        ↓
   [GATE 2] Pre-Production Approval
        ↓
[BATCH F] Production & Visual Prompts
        ↓
   [GATE 3] Visual Approval
        ↓
[BATCH G] Post-Production & Delivery
        ↓
[OPTIONAL] Batch H — VFX & Animation
[OPTIONAL] Batch I — Audio & Music Scoring
[OPTIONAL] Batch J — Budget, Legal & Distribution
[OPTIONAL] Batch K — Episodic & Series
        ↓
   [FINAL] Delivery Package
```

> **Note**: Batches H, I, J, and K are optional modules for films requiring deep-dive VFX, audio/music, business/distribution planning, or a serial workflow. These modules can be run in parallel or after Batch G.

## Context Limits & AI Upload Strategy

This repository has large modules tailored for modern AIs but can be uploaded sequentially for AIs with strict context limits.

### Token Estimates per File

| File | Lines | Estimated Tokens | Notes |
|------|-------|------------------|-------|
| `SKILL.md` | 400 | ~3,200 | Always load |
| `modules/01-story-intake.md` | 172 | ~1,400 | Batch A |
| `modules/02-character-design.md` | 3,457 | ~27,700 | Batch B (largest module) |
| `modules/03-environment-world.md` | 87 | ~700 | Batch C |
| `modules/04-pre-production.md` | 327 | ~2,600 | Batch D–E |
| `modules/05-production.md` | 271 | ~2,200 | Batch F |
| `modules/06-post-production.md` | 362 | ~2,900 | Batch G |
| `modules/07-prompt-bank.md` | 1,973 | ~15,800 | Reference (open anytime) |
| `modules/08-film-prompt-engineering.md` | 326 | ~2,600 | Reference |
| `modules/09-ai-platform-guide.md` | 293 | ~2,300 | Reference |
| `modules/10-vfx-animation.md` | 289 | ~2,300 | Reference (VFX/animation) |
| `modules/11-audio-music-scoring.md` | 291 | ~2,300 | Reference (audio/music) |
| `modules/12-budget-legal-distribution.md` | 337 | ~2,700 | Reference (business/legal) |
| `modules/13-episodic-series.md` | 302 | ~2,400 | Reference (series) |
| `modules/99-module-map.md` | 102 | ~800 | Always load |
| `templates/production-bible-template.md` | 242 | ~1,900 | Template |
| `examples/hujan-di-desa-nenske-production-bible.md` | 312 | ~2,500 | Example |
| `references/02-countries.md` | 226 | ~1,800 | Character database for 80+ countries |
| `references/02-prompts.md` | 327 | ~2,600 | 500+ ready-to-use character prompts |
| `references/07-culture.md` | 368 | ~2,900 | Global cultural encyclopedia |
| `references/07-depth.md` | 95 | ~800 | Character depth systems |
| `references/07-body-design.md` | 76 | ~600 | Body design: hair, hands, eyes, skin |
| `references/07-specialized.md` | 51 | ~400 | Specialized reference (historical, fantasy, etc.) |

> **Note**: Token counts in the table above are rough estimates; actual usage depends on the AI model's tokenizer. Images, attachments, or rich-text formatting may increase token usage.

### Recommendations by AI Model

| Model | Context Window | Strategy |
|-------|----------------|----------|
| **Gemini 1.5 Pro/Flash** | 1M+ tokens | Upload all files at once |
| **Claude 3.5 Sonnet** | 200K tokens | Upload all for short films; load only active ones for complex films |
| **Claude 3 Haiku** | 200K tokens | Upload all *if* AI is capable; loading active only is preferred |
| **GPT-4o** | 128K tokens | Load active modules + `SKILL.md` + `99-module-map.md`; avoid uploading all |
| **GPT-4 / local models** | 8K–32K tokens | Upload only the currently active module |

### For AIs with Strict Context Limits

**Do not upload all files at once if your AI has a tight context limit.** Load modules sequentially by batch:

1. Start with `SKILL.md` + `modules/01-story-intake.md` + `modules/99-module-map.md`.
2. For Batch B: load `modules/02-character-design.md`.
3. Load `modules/03-environment-world.md` during Batch C.
4. Load `modules/04-pre-production.md` during Batch D–E.
5. Load `modules/05-production.md` during Batch F.
6. Load `modules/06-post-production.md` during Batch G.
7. `modules/07-prompt-bank.md` can be opened anytime as a reference.
8. `modules/99-module-map.md` should be loaded alongside `SKILL.md` for quick reference.

> **Note for Claude 3.5 Sonnet (200K)**: For complex films with many characters or highly detailed prompts, load only the active module despite the large 200K context window. This preserves room for lengthy AI outputs.

> For complete upload guidelines, refer to `modules/99-module-map.md`.

## Troubleshooting

| Problem | Cause | Solution |
|---------|-------|----------|
| AI immediately generates the film without intake | AI didn't load SKILL.md or modules are incomplete | Re-upload `SKILL.md` and ask AI to read the workflow instructions |
| AI forgets gate approvals | Context overload or files are too long | Load only active modules; remind AI to ask for approval |
| AI generates unsafe content | User prompt contains harmful material | AI must politely refuse; refer to safety in `SKILL.md` |
| Output is inconsistent across shots | AI didn't see the model sheet or character bible | Attach model sheet and core visual descriptions in every prompt |
| AI thinks this is just a character skill | Film pipeline files haven't been loaded | Upload `modules/04-`, `05-`, `06-` and explain this is a film pipeline |

## Security

- No NSFW content or excessive violence
- No unauthorized deepfakes
- No copyright infringement
- No impersonation without consent
- Respect cultures and avoid negative stereotypes

See [SECURITY.md](SECURITY.md) for the complete security policy.

## How to Contribute

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for full guidelines and [SECURITY.md](SECURITY.md) for our security policy.



Here are some ways you can help:
- Report bugs or typos via issues.
- Add Production Bible examples for other films in the `examples/` folder.
- Improve translations or clarifications.
- Test this skill across your favorite AI platforms and report the results.

## Version

- **v1.0** — Stable open-source release: complete modular film director pipeline (A–K), Production Bible template & example, VFX/audio/budget/series modules, prompt engineering, and open-source documentation.
- **v0.9-beta** — Pre-release internal: episodic series, advanced prompt engineering, sample Production Bible.
- **v0.8-beta** — Pre-release internal: VFX/animation, audio/music scoring, budget/legal/distribution, Production Bible template.
- **v0.7-beta** — Pre-release internal: structure simplification, merged modules, context limit docs.
- **v0.1-beta** — Original single-file character encyclopedia.

## License

[MIT](LICENSE) — use, fork, remix.

---

**Disclaimer**: This repo is an AI tool for filmmakers and creators. Users remain fully responsible for the content they generate. Ensure all outputs comply with the laws, ethics, and policies of the AI platform you are using.
