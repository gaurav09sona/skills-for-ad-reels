---
name: ad-creative-engine
description: Turn a winning Meta static ad into a complete testing matrix — copy variations, new static ad images via GPT Image 2, and the winners animated into video via fal.ai (Kling, Seedance) — with cost quoted before every run, a hard budget cap, every asset saved locally, and a full prompt/cost log. Reads the brand foundation files (brand/brand-dna.md, brand/brand-voice.md, brand/icp-cards.md) so every variation is on-brand and ICP-targeted. Trigger on any request to generate ad variations, remix or scale a winning ad, build a creative testing matrix, generate static ads or ad images, animate a static into video, make AI video ads or b-roll, or compare image/video models. Also trigger on /generate, /ad-engine, or mentions of GPT Image, Nano Banana, Kling, Veo, Seedance, or fal.ai.
---

# Ad Creative Engine

One pipeline for paid-social creative: a winning static goes in, a Meta-ready testing matrix comes out — copy variations, image variations, and the best statics animated into video. **Everything runs through the fal.ai API — one key, one pay-as-you-go bill.** Statics default to GPT Image 2 (`fal-ai/gpt-image-2/edit` for reference-based variations — best-in-class text rendering for on-image copy); video uses Kling for cheap motion or Seedance for audio/UGC feel. Everything is quoted before it runs, capped by a budget, saved locally, and logged.

This replaces the subscription tools (Higgsfield, Krea, Freepik AI) with pay-per-asset generation — but the real edge is context: subscription tools can't read the brand's DNA file, banned-words list, or ICP voice-of-customer language. This skill won't write a line of copy without them.

## The three modes

**Matrix** (the default when the user has a winning ad, hooks, or a brief): copy variations + matching static image variations. Requires the brand foundation files and a reference — this mode is a remix machine, never a from-scratch generator.

**Animate**: take chosen statics (usually matrix winners) and turn them into short video ads via fal.ai. No foundation files required if the user just says "animate these two."

**Direct**: one-off generation requests — product b-roll, background plates, a hero shot to comp into Figma. Route to the cheapest model that meets the bar (see [references/models.md](references/models.md)).

Modes chain naturally: matrix → user picks winners → animate. Never animate before the user has picked — don't pay to animate losers.

## Hard rules

1. **Quote before you fire.** Show a per-asset cost table (asset, model, est. cost, total) before submitting anything. The manifest's `estimated_cost` fields feed the script's budget check — estimate honestly, round up.
2. **Budget cap.** Default **$3.00** per session unless the user sets one; a full matrix + video run typically needs ~$5, so propose the number in the quote and let the user confirm. Track cumulative session spend by summing this session's entries in `generations/log.jsonl`. Never silently exceed the cap.
3. **Batch brake.** More than 12 jobs in one run, or any run over $5, needs explicit confirmation even if it's under budget.
4. **Reference required for matrix mode.** A winning ad (image file in the project folder + pasted copy), hooks from `./hooks/`, or a brief from `./briefs/`. If the user wants to start from scratch, point them at Hook Writer first.
5. **Foundation files required for any copy.** Read ALL THREE before writing a word: `./brand/brand-dna.md`, `./brand/brand-voice.md`, `./brand/icp-cards.md` (agency projects: `./clients/[client]/brand/`). Missing file → stop and name the foundation skill to run. Use real voice-of-customer phrases from icp-cards.md; never use "Don't Use" words from brand-voice.md; never violate forbidden tones or unapproved claims.
6. **One provider: fal.ai.** Every job — statics, video, audio — goes through fal.ai endpoints. Statics default to GPT Image 2 (`fal-ai/gpt-image-2/edit` when there's a reference, `fal-ai/gpt-image-2` from scratch) at `quality: "medium"` for exploration — the endpoint defaults to high ($0.219/image vs $0.061), so always set quality explicitly.
7. **Local-first.** Every output downloads to disk immediately (fal URLs are signed and expire). The deliverable is always a local path, never a remote URL. No OpenAI key is ever needed — everything runs on the single fal.ai key.
8. **Log everything.** Every job — success or failure — appends to `generations/log.jsonl` with prompt, model, cost, seed, and local path. The log powers the gallery and makes winners reproducible.
9. **Never expose a key.** Keys load from files/env; never print or paste them.

## Workflow

### 1. Key

One key for everything: check `.env` in cwd, then the `FAL_KEY` env var, then `~/.config/fal/.env`. Missing → fal.ai → Settings → API Keys, load $10 of pay-as-you-go credit, save as `FAL_KEY=<key>`.

### 2. Scope the run

For **matrix** mode, confirm (or infer from the request): variation count (standard 5 / full 10), target persona if icp-cards.md has several, product focus, angles to hit or avoid, dimensions (1:1 / 4:5 / 9:16 — default to the reference's), and whether to include video for the winners in this session. Verify the reference image exists in the project folder — if the user uploaded it to chat instead, ask them to drag it into the folder.

### 3. Write the copy variations (matrix mode)

Read [references/variation-dimensions.md](references/variation-dimensions.md) — hook angles, length distribution, CTA approaches, emotional registers, image treatments, and the anti-patterns (the reword trap especially) — and [references/static-formats.md](references/static-formats.md) for the ad format library with GPT Image 2 briefing notes per format. **Format is the biggest lever: a 5-batch spans at least 3 formats** (e.g. hero, testimonial, comparison chart), matched to funnel stage. Each variation: format, primary text, headline (≤40 chars), description (≤30 chars), and the on-image text direction that feeds its image prompt. Every variation must differ on at least one real dimension beyond wording.

### 4. Build the manifest and quote

One manifest covers the whole run — statics and video together (see [references/manifest.md](references/manifest.md)). Every job names a fal endpoint; any `*_url`/`*_urls` argument holding a local file path (reference ads, prior outputs) auto-uploads to fal storage — just use local paths.

Then show the quote table (rules 1–3) and get the budget squared away.

### 5. Run

```bash
~/.config/ad-creative-engine/venv/bin/python3 \
  <SKILL_DIR>/scripts/generate.py \
  --manifest path/to/manifest.json --budget <approved_budget>
```

`<SKILL_DIR>` is this skill's base directory — the harness states it when the skill loads. Always resolve scripts from there, never from a hardcoded install path, so the skill works whether it was git-cloned into `~/.claude/skills/` or uploaded through the Claude app (which stores skills in its own managed folder). The venv lives at a stable path independent of install method; if it's missing, create it first: `python3 -m venv ~/.config/ad-creative-engine/venv && ~/.config/ad-creative-engine/venv/bin/pip install fal-client python-dotenv requests`.

The script refuses to submit anything if the manifest total exceeds `--budget`. Jobs run in parallel; every output lands in the manifest's `output_dir`; every job appends to `generations/log.jsonl`.

### 6. Package the output (matrix mode)

Save to `./copy/[brand-name]-variations-[YYYY-MM-DD]/` (agencies: under `./clients/[client]/`):
- `variations.md` — every copy variation with its dimension labels, image file reference, and a **Top 3 picks for testing first** section with reasoning
- `variation-1.png` … `variation-N.png` — the generated statics
- `reference.png` — a copy of the original winning ad for side-by-side comparison
- any videos as `variation-N-video.mp4`

Report actual per-asset costs, run total, and session total vs. budget.

### 7. Refresh the gallery

```bash
python3 <SKILL_DIR>/scripts/gallery.py --log generations/log.jsonl --out generations/gallery.html
```

Self-contained local masonry grid of everything ever generated — click any asset for its prompt, model, cost, and path. Offer to `open generations/gallery.html`. (Stdlib-only; plain `python3` is fine.)

## Model routing

Full catalog with prices in [references/models.md](references/models.md). The short version:

- **Statics**: GPT Image 2 edit — `quality: "medium"` ($0.061 @1024²) for exploration, `"high"` ($0.219) for finals/production. A 10-image matrix at medium ≈ $0.61; at high ≈ $2.19. Nano Banana Pro is the alternate for product-in-scene composites.
- **Video**: Kling image-to-video for cheap silent motion; Seedance 2.0 when the ad needs native audio or UGC feel ($1.51 per 5s @720p). Test at 480p, finalize at 720p+.
- **Direct mode**: FLUX schnell for throwaway drafts (sub-penny), then up-tier as quality demands.

Before first use of any fal model whose `verified` date in models.md is missing or >30 days old, fetch its fal.ai model page to confirm endpoint + price and update the row — prices drift, and a stale price breaks the quote.

## Failure handling

Failed jobs are logged with `"status": "failed"`; treat retries as new spend. `422` on a URL → re-upload the file; `500` → soften medical/promissory phrasing and retry once; `429` → drop `--max-workers` to 2; balance errors → the user needs to top up fal credit. Images that drift off-brand → tighten prompts with exact hex codes and font names from brand-dna.md. Visual sameness across variations → change layout/background per treatment dimension, not just overlay text. One retry per job, then check with the user.
