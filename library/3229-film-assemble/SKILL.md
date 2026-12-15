---
name: film-assemble
description: Assembles the rendered clips into one final cut — concatenates them in the edit-plan order (straight cuts), lays in the music bed, and adds subtitles (burned-in or soft) via ffmpeg, saving projects/project-name/final.mp4. Use after the clips are rendered (/film-render) and the edit/sound/subtitle plans exist, to produce the actual deliverable. Local/free; needs ffmpeg.
allowed-tools: Read Write Edit Glob Grep Bash
---

# film-assemble — render the final cut from clips + plans (ffmpeg)

The last stage: turn the chained clips and the planning docs into a single deliverable
`projects/<title>/final.mp4`. It executes the **straight-cut** assembly the wiki treats as the
default, adds the music bed, and applies subtitles. **Free and local** — wraps ffmpeg via
`.agents/scripts/assemble-video.py`.

**Argument**: `title` (else identify the active project).

> Scope: **straight cuts** (the wiki default) + music bed + subtitles. Crossfades/dissolves, frame-
> accurate trims, audio mixing/ducking, and color grading are an **NLE job** (DaVinci/Premiere) — this
> skill produces a correct assembly to finish there, or a festival/social-ready cut when straight cuts
> are enough.

## Read the methodology (DRY)
- `wiki/concepts/straight-cut-vs-transition.md` — why straight cut is the default; when a transition is actually warranted.
- `wiki/concepts/shot-length-rhythm.md` — trims/order serve the rhythm from `edit-plan.md`.
- `wiki/concepts/sound-layering.md` — where the music bed sits vs. clip native audio.
- `wiki/concepts/subtitles.md` — burn-in vs. soft, the festival checklist (matches `/film-subtitle`).

## Inputs
- `projects/<title>/edit-plan.md` (`/film-cut`) — **the cut order** and rhythm/transition notes. This decides the clip sequence.
- `projects/<title>/videos/*.mp4` + `videos/index.md` (`/film-render` / `/film-frames`) — the actual clips to assemble.
- `projects/<title>/sound-plan.md` (`/film-sound`) + any music file (e.g. a Suno export the user dropped in) — the music bed. (Clips from Kling/Seedance/Veo may already carry **native audio** — keep it unless the plan replaces it.)
- `projects/<title>/subtitles.srt` / `subtitle-plan.md` (`/film-subtitle`) — subtitles and whether to burn or soft-mux.
- If `edit-plan.md` or clips are missing → point the user to `/film-cut` / `/film-render` and stop.

## Workflow
1. **Preflight (no work).** Confirm ffmpeg via `uv run python .agents/scripts/assemble-video.py --clips <one clip> --out /tmp/x.mp4 --dry-run` (a real run needs ffmpeg; if missing, relay the install hint and stop).
2. **Build the cut order.** From `edit-plan.md`, produce an **ordered clip list** (`projects/<title>/videos/order.txt`, one clip path per line, in cut order). Verify each referenced clip exists in `videos/`; flag any gap (missing render) and stop or confirm before proceeding.
3. **Decide audio & subtitles** from the plans:
   - Music bed present and meant to replace? → `--audio <music file>`. Keep clip native audio instead? → omit `--audio`. Silent pass? → `--mute`.
   - Subtitles: burn-in (festival/social-safe) → `--srt <file> --burn-subs`; soft track → `--srt <file>` only; none → omit.
4. **Assemble.** Run the helper:
   ```bash
   uv run python .agents/scripts/assemble-video.py \
     --clips @projects/<title>/videos/order.txt \
     --out projects/<title>/final.mp4 \
     [--audio projects/<title>/<music>.mp3] \
     [--srt projects/<title>/subtitles.srt [--burn-subs]] \
     [--mute]
   ```
   Run `--dry-run` first to show the ffmpeg command, then execute.
5. **Report.** The output path + duration (probe with `extract-frames.py --probe`), and **what was left for the NLE** (any transition in `edit-plan.md` that isn't a straight cut, any audio mix/ducking, color). Don't silently drop a planned dissolve — call it out as a manual finishing step.

## Output
- `projects/<title>/final.mp4` (+ `videos/order.txt`). All under git-ignored `projects/`.

## Troubleshooting
- **ffmpeg missing** — install it (`sudo apt-get install -y ffmpeg` / `brew install ffmpeg`).
- **Clips won't concat / look wrong** — mismatched resolution or fps across clips; the helper re-encodes (libx264) so size differences resolve, but normalize fps/resolution at render time for best results. Keep aspect ratio consistent in `/film-render`.
- **Subtitle path errors** — the `subtitles=` filter is picky about characters in the path; keep the `.srt` under the project folder with a simple name.
- **A planned dissolve/crossfade** — not done here (straight-cut only); apply it in an NLE or as a follow-up ffmpeg `xfade` pass.

## Pipeline position
- Upstream: `/film-cut` (order), `/film-render` (clips), `/film-sound` (music), `/film-subtitle` (subtitles).
- This is the **final stage** — the deliverable. For a 20-min film, assemble **per scene/sequence** first, then concatenate the sequence cuts (same helper) to keep each ffmpeg run small and reviewable.

## Principles
- `reference/` and `wiki/` are read-only. Output goes only to `projects/`. Never commit clips or the final render. Commit only when asked.
