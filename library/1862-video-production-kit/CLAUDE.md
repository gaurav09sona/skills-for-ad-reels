# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A **Claude Code skill** with two layers: a **toolbox** of standalone bash recipes (`scripts/`, each a self-contained `ffmpeg` / `ffprobe` / `Pillow` shell pipeline) and a **pipeline** layered on top — a documented end-to-end workflow for compiling storytelling videos from stills, narration, and music (see `references/workflow.md`). There is no application, no build, no test suite; the pipeline is composition-by-convention, not code. Current focus: informal documentary; the same shape applies to any storytelling video whose source material is stills + voice + score.

`SKILL.md` is the source of truth for the recipe catalog and is what Claude Code loads when the skill is installed. `README.md` is the GitHub-facing version of the same. `references/workflow.md` is the source of truth for the end-to-end pipeline. Keep these in sync when adding or changing a recipe or revising the pipeline.

## Running recipes

There is no build/lint/test step. To exercise a recipe, invoke it and eyeball the resulting mp4:

```sh
scripts/<recipe>.sh <positional args>
ffprobe -v error -show_entries stream=codec_type,duration -of default=nw=1 tmp/out.mp4
open tmp/out.mp4   # macOS preview
```

Argument shape, defaults, and edge cases are documented per-recipe in `SKILL.md` — read that before changing a script's CLI.

## Architecture

**Independent scripts at the toolbox layer; orchestration at the pipeline layer.** There is no shared bash library and no config file *inside `scripts/`* — each recipe stands alone, takes positional args (with optional knobs as env vars), reads inputs from disk, writes a single output file, and exits. The one deliberate exception is `scripts/build_cache.sh`: you *source* it (it defines the `cached_beat` shell function) rather than execute it, and it produces no media — it's a build-time helper for iterative `build_*.sh` scripts, not a recipe. Pipeline composition happens one level up: per-project `build_*.sh` scripts chain recipe invocations, and `references/workflow.md` documents the canonical phase sequence (author → source → narrate → per-cue build + review → reel chain + music → publish). Resist the urge to factor out a `lib/common.sh` *into the toolbox layer*; the duplication is intentional so users can copy any one script out of the kit and have it work. Cross-recipe wiring belongs in the project's build script, not in the kit.

**Four layers, by directory:**

- `scripts/` — the live recipes. Currently 26: `image_prep`, `ken_burns`, `title_card`, `closing_card`, `caption_overlay`, `caption_wrap`, `subtitle_burn`, `srt_burn`, `yt_caption_fetch`, `bibliography_card`, `crawl`, `static_composite`, `image_overlay`, `lowres_frame`, `spotlight`, `text_spotlight`, `pdf_page_render`, `split_screen`, `sidebyside`, `trim_window`, `scale_canvas`, `audio_attach`, `crossfade`, `music_bed`, `credits_sync`, `source_credit`. No "planned" entries — every recipe in SKILL.md has a script, and every script has a SKILL.md entry. The one exception is video section download, which is documented in SKILL.md as a direct `yt-dlp --download-sections` one-liner (no kit script needed). Also in `scripts/` but *not* counted as a recipe: `build_cache.sh`, the sourced `cached_beat` helper (see the architecture note above) — it has a SKILL.md entry under its own heading but isn't a positional-args, media-producing recipe.
- `tools/` — non-recipe utilities. Currently `init_project.sh` (bootstraps a new project against the kit per `references/workflow.md`'s layout) and `templates/` (the MD / bash templates + pre-generated placeholder image + silent narration mp3 that init copies into new projects). Kept separate from `scripts/` to preserve the "scripts/ = standalone ffmpeg pipelines" invariant — meta-tools don't pollute the recipe surface.
- `references/` — pipeline and recipe-internals docs:
  - `workflow.md` — the end-to-end pipeline (Phase 0 author → Phase 5 publish). Canonical entry point when starting a new project against the kit.
  - `cue-format.md` — markdown convention for `script.md` cue-sheets, plus the [Composition patterns](references/cue-format.md#composition-patterns) playbook for multi-cue assembly (narration-driven cue length, silence-gap concat, mixed audio sources, reel-level build script).
  - `ffmpeg-zoompan.md` — focal-point math, AR-fit, pan, and pixel-jitter mitigation for `ken_burns.sh`.
  - `ffmpeg-text-rendering.md` — drawtext vs. PIL+overlay decision matrix for caption / title / closing / bibliography recipes.

  When a recipe's ffmpeg invocation looks non-obvious, the explanation lives in the relevant reference doc, not in script comments.
- `assets_sample/` (gitignored) — `images/`, `narrative/`, `background_sound/`. The kit deliberately ships no media; users drop their own files in. Recipe examples in SKILL.md reference paths under here.

## Invariants future recipes must preserve

These aren't enforced by tests — they're what makes recipes chainable. Break one and downstream scripts silently misbehave.

1. **Output artifacts go to `./tmp/` (or `./output/`), never `/tmp`.** Both are gitignored. This is also captured in project memory (`project-local-tmp`).
2. **Audio stream duration == video stream duration.** Producers (`audio_attach`, `title_card`, `closing_card`, `ken_burns`, etc.) must `apad` or otherwise pad audio to match the video length. `crossfade.sh` chains via `acrossfade`, which assumes both inputs have audio of the right length — if it doesn't, the AV sync slips by the gap. `audio_attach.sh` was specifically hardened for this; mimic that pattern.
3. **Scripts are `#!/usr/bin/env bash` with `set -euo pipefail`.** No exceptions. **Stay bash-3.2 compatible** so the kit runs on default macOS bash without users installing a newer one — no `${var,,}` lowercase substitution (use `tr '[:upper:]' '[:lower:]'`), no `mapfile`/`readarray`, no associative arrays. `awk` is your friend for fractional arithmetic since bash `$(( ))` is integer-only.
4. **Stdout = output path (or nothing); errors go to stderr.** Don't print progress chatter to stdout — it breaks `$(...)` capture patterns.
5. **Positional args first, env vars for rarely-tuned knobs.** `XFADE_DUR`, `PAD_BETWEEN`, `CAPTION_FONT`, `TITLE_FONT`, `SUB_FONT` are env-var overrides — don't promote them to positional unless they become commonly varied. **`KB_PRESCALE_W` in `ken_burns.sh`** is the load-bearing one to know before touching that script: default `8000` suppresses zoompan pixel jitter, but a 1210×3487 portrait source pre-scaled to 8000-wide becomes ~23052 tall ≈ 737 MB RGBA per buffer → OOM. Drop to `3000`–`4000` for very tall sources. See the `ken_burns.sh` entry in SKILL.md for the full note.
6. **Match SKILL.md's voice when documenting.** Recipe blocks in SKILL.md are verbose on purpose: they explain *why* a default exists and what the failure mode is when you exceed it. New recipes get the same treatment.

## Dependencies

- `ffmpeg` + `ffprobe`, any modern build with `libx264` and `aac` (`brew install ffmpeg`).
- Python 3 + Pillow for any recipe that renders text via PIL (the card recipes — `title_card`, `closing_card`, `caption_overlay`, `bibliography_card` — plus `subtitle_burn`, `srt_burn`, `spotlight`, `text_spotlight`, `crawl`): `pip3 install --user Pillow`.
- Default CJK font is `/System/Library/Fonts/Supplemental/Songti.ttc` (macOS). On Linux, set `CAPTION_FONT` / `TITLE_FONT` / `SUB_FONT` env vars to a font that covers your character set.

## Stylistic note for title cards

Project memory `title-card-style` captures the user's preference: documentary title cards look better with a darkened textural image backdrop (the `BACKGROUND` argument to `title_card.sh`) than plain black. When generating examples or applying the kit to a new project, default to the image-backdrop form unless the user asks for solid black.
