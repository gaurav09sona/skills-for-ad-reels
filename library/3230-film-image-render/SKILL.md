---
name: film-image-render
description: AUXILIARY, off-pipeline helper (not part of the main harness) — optionally renders image-prompts.md / storyboard.md grids or stacks into actual PNGs by calling the OpenAI image API (gpt-image-2), saving to a project images folder. Use only when someone explicitly wants the API path and has OPENAI_API_KEY. For Codex built-in image_gen start/end keyframes for video production, use film-keyframe-imagegen instead.
allowed-tools: Read Write Edit Glob Grep Bash AskUserQuestion
---

# film-image-render — render prompt grids/stacks into real images (auxiliary, OpenAI API)

> **Auxiliary / off the main pipeline.** The core pipeline ends at image *prompts*; rendering is
> normally done by the user in their own image tool (ChatGPT, Nano Banana, …). This skill is an
> opt-in convenience for automated rendering and is intentionally **not** a Claude slash command.

Turns the prompts from `/film-image-prompt` (and the grid/stack plan from `/film-storyboard`) into
actual image files by calling **OpenAI `gpt-image-2`** through the helper
`.agents/scripts/gen-image.py`. This is the only skill that calls an external API and spends money.

For Codex built-in `image_gen` start/end keyframes that use project references in
`projects/<title>/wiki/` and `projects/<title>/images/`, use `film-keyframe-imagegen`. Keep this
skill for the explicit API grid/stack workflow.

**Argument**: the title (if omitted, identify the active project — same rule as `film-scenario`).

## Prerequisites (the API path)
- **`OPENAI_API_KEY`** (a billable OpenAI **API** key — *not* the ChatGPT/Codex login) in the repo's
  `.env` (git-ignored). If absent: tell the user to `cp .env.example .env` and paste their key, then
  **stop** — do not call anything. (`OPENAI_KEY` is also accepted.)
- **gpt-image-2 needs OpenAI organization verification.** If the API returns `403 ... must be
  verified`, the user must verify their org at platform.openai.com before this works.
- **Opt-in + confirm.** Generation costs money. Always show the plan (image count, size, quality,
  approx cost from `--dry-run`) and get explicit confirmation **before** the first real call.

## Read the methodology (what to render)
The prompt files already encode the methodology — this skill executes them. Skim for the rendering
parameters only:
- `wiki/concepts/image-grid-vs-stack.md` — grid = **1536x1024** (~16:9), stack = **1024x1536** (~9:16).
- `wiki/concepts/reference-consistency.md`, `wiki/concepts/mood-reference.md` — which references to attach.
- `wiki/entities/nanobana.md` is the methodology's primary tool; here the **execution backend is
  OpenAI gpt-image-2** (chosen because a key is configured). Keep the two layers distinct.

## Inputs
- `projects/<title>/image-prompts.md` (primary — per-scene prompts). If missing → point the user to `/film-image-prompt`.
- `projects/<title>/storyboard.md` (optional — its grid/stack grouping decides size per scene).
- Reference images (optional but recommended for character consistency):
  `projects/<title>/references/` and any character-sheet paths noted in `projects/<title>/wiki/style.md`.

## Workflow
1. **Preflight (no spending).**
   - Confirm the key is available (env or `.env`). If not, stop with the setup instruction above.
   - Build the render list from `image-prompts.md`: one entry per scene grid/stack (prompt, size from
     its aspect ratio, references to attach). Individual-panel re-renders are a follow-up, not the
     default — rendering at grid/stack level keeps cost down.
   - Run each entry through the helper with `--dry-run` to get the plan + approx cost, and total it.
2. **Confirm.** Use **AskUserQuestion** to show `{N images, sizes, quality, ~$total}` and ask whether
   to proceed (all / a subset / cancel). Default quality `medium`; mention `high` costs more.
3. **Render.** For each confirmed entry:
   ```bash
   uv run python .agents/scripts/gen-image.py \
     --prompt-file <tmp prompt> \
     --out projects/<title>/images/<scene-id>.png \
     --size <1536x1024|1024x1536> --quality <low|medium|high> \
     [--ref <character-sheet> --ref <background-sheet> ...]
   ```
   With references the helper uses the image-edits endpoint (better consistency); without, plain
   text-to-image. One file per scene (the script suffixes `-1/-2` when `--n>1`).
4. **Index.** Write `projects/<title>/images/index.md` — a table: `scene-id | file | size | refs used | prompt (one line)`, so characters/scenes are easy to review and re-render.
5. **Review & re-render.** Report the files written. For a panel that drifts, re-render that scene
   **re-attaching the same references + mood reference** (`reference-consistency` / `mood-reference`).

## Output
- `projects/<title>/images/*.png` + `projects/<title>/images/index.md` (all under git-ignored `projects/`).

## Troubleshooting
- `403 ... must be verified` — gpt-image-2 requires OpenAI org verification; verify the org, or fall back to prompt-only.
- `no OPENAI_API_KEY` — the `.env` key is missing or misnamed; it must be `OPENAI_API_KEY` or `OPENAI_KEY`.
- Cost numbers from `--dry-run` are **approximate** — confirm against current OpenAI pricing.

## Alternative backend (when available)
If the Codex CLI is set up and working, the same render can be handed to Codex (which uses its
built-in `image_gen` tool, no API key) via `.agents/scripts/codex-handover.sh`. The OpenAI API path
above is the default here because it does not depend on Codex.

## Pipeline position
- Upstream: `/film-image-prompt` (prompts), `/film-storyboard` (grouping).
- Downstream: `/film-video-prompt` — the rendered images become start frames for video prompts.

## Principles
- `reference/` and `wiki/` are read-only. Outputs go only to `projects/`. Never commit `.env` or images.
- Never spend without an explicit confirmation in this session. Commit/push only when the user asks.
