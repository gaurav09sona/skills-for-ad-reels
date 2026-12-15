---
name: nik-auto-animation
description: Create timestamp-locked full-screen SVG B-roll from SRT or scripts with semantic storyboarding, dark or light themes, thirteen animation categories, Lieflat chart-motion templates, GSAP timelines, screenshot QA, versioning, offline HTML, and silent H.264 export. Use for narrated explainers, motion-graphics inserts, STEM diagrams, maps, data stories, product demos, flowcharts, hand-drawn or text motion, and deterministic interactive or game-like visuals.
---

# Nik-auto animation

Create a local animation project. Use Codex itself for semantic analysis, visual reasoning, code generation, and screenshot review. Do not call an external AI API.

## Fixed defaults

- Output role: full-screen B-roll for an existing video.
- Audio: none. Preserve the original video's audio in the editing workflow.
- Captions: none. Never place full transcript sentences on screen.
- On-screen text: up to 4 short keywords per scene; prefer labels shorter than 10 Chinese characters.
- Canvas: 2048 × 1536, 4:3.
- Frame rate: 30 fps.
- Video: silent MP4, H.264, `yuv420p`.
- Source: always retain a standalone HTML file.
- GIF: never create.
- Timing: exactly follow the SRT cue boundaries.
- Theme: use `dark` by default; use `light` when requested. Record the choice in `storyboard.json`.
- Animation category: choose one primary category per scene from `references/animation-categories.md`.
- Visual system: follow `references/visual-language.md` and the selected theme in `references/themes.md`.
- Project root: use a user-specified folder; otherwise create `nik-auto-animation-projects/<project-slug>` under the current workspace.

Read these files before the corresponding stage:

- Before storyboarding: `references/storyboard-schema.md`
- Before choosing visuals: `references/animation-categories.md`
- For quantitative, ranked, temporal, funnel, or network scenes: `references/lieflat-charts.md`
- Before writing HTML: `references/visual-language.md` and `references/themes.md`
- Before QA or export: `references/qa-checklist.md`
- When creating or updating project state: `references/workflow.md`

## Mandatory workflow

Do not skip or reorder stages. Continue end-to-end without asking for approval at every stage unless essential source information is missing.

### A. Ingest the source

1. Create a new project folder under the selected project root.
2. Preserve the original input as `input/source.srt` or `input/source.txt`.
3. For SRT, run:

```powershell
node scripts/parse-srt.mjs <source.srt> <source.json>
```

4. Record the source duration and cue count in `workflow-state.json`.

Gate: the original source, parsed `source.json`, and source totals all exist.

### B. Create the semantic storyboard

Create `storyboard.json` using the required schema. Group adjacent cues by complete meaning, not by equal duration. Map every cue to exactly one scene.

For each scene:

- Summarize the meaning without changing the author's claim.
- Choose one dominant visual metaphor.
- Use only concepts that have appeared by that scene's end time.
- Keep essential names, numbers, causal direction, comparisons, and sequence.
- Use keywords as graphic labels, never as subtitles.
- Assign one `visualCategory` whose motion grammar explains the meaning rather than merely decorating it.

Also create `storyboard.md` in plain Chinese for the user.

Gate: every cue maps once, and every scene has a meaning, metaphor, category, pattern, keywords, and beats.

### C. Validate time and order

Run:

```powershell
node scripts/validate-storyboard.mjs <source.json> <storyboard.json>
```

Do not proceed until it exits successfully. Fix the storyboard, not the validator.

Gate: the validator exits successfully with no timing or ordering errors.

### D. Choose visual metaphors

1. Select the project theme using `references/themes.md`.
2. Select one primary animation category for every scene using `references/animation-categories.md`.
3. Select the semantic pattern from `references/visual-language.md`.
4. When data is the evidence, select and record a Lieflat template using `references/lieflat-charts.md`.

Use `https://svganimate.ai/en/gallery` as a public visual reference library. Recreate the visual grammar independently; keep the project free of that site's branding and private implementation.

For interactive and mini-game categories, encode a deterministic autoplay sequence in the GSAP timeline. Optional preview controls may change state only outside capture mode; `seek(ms)` remains the source of truth for screenshots and MP4.

Gate: every scene has one documented category, one semantic pattern, and a theme-compatible visual treatment.

### E. Generate SVG and the GSAP timeline

1. Start from `assets/animation-shell.html`.
2. Generate `animation.html` as one standalone project file.
3. Use a 2048 × 1536 SVG `viewBox`.
4. Put each scene in one top-level `<g data-scene-id="..." data-category="...">`.
5. Position scene changes at absolute SRT times; do not estimate scene duration.
6. Expose this runtime contract:

```js
window.__SVG_BROLL__ = {
  durationMs,
  seek(ms),
  play(),
  pause()
};
```

7. Make `?frameMs=1234&capture=1` pause and render the exact requested frame.
8. Avoid independent CSS animations that ignore `seek(ms)`.
9. Do not add audio, captions, subtitle bars, or GIF logic.
10. For a Lieflat scene, add `data-template-ref="lieflat:CODE"` to its top group and drive every reveal, counter, rank, or stream from the master timeline.

Bundle GSAP into the HTML so it works offline:

```powershell
node scripts/bundle-html.mjs <animation.html> <animation.html>
```

Run:

```powershell
node scripts/validate-animation.mjs <animation.html> <storyboard.json>
```

Gate: the offline bundle and animation structure validators both exit successfully.

### F. Capture and inspect keyframes

Run:

```powershell
node scripts/capture-keyframes.mjs <project-folder>
```

Inspect every image in `qa/`. Check all items in `references/qa-checklist.md`. Fix the HTML and recapture until all blocking checks pass. Save the result in `qa/qa-report.md`.

Gate: every captured checkpoint is inspected and `qa-report.md` records a pass.

### G. Preview, revise, and version

Before any user-requested revision, archive the current state:

```powershell
node scripts/version-project.mjs <project-folder>
```

Show or open `animation.html` for local preview. Apply requested changes only to the relevant scenes, then repeat stages C, E, and F as needed. Never overwrite an accepted version without archiving it.

Gate: the preview opens and an immutable `versions/vNNN/` snapshot exists.

### H. Export

Export only after storyboard validation and screenshot QA pass:

```powershell
node scripts/export-mp4.mjs <project-folder>
```

Verify the output with `ffprobe`. Keep `animation.html` and the final MP4 in `exports/`.

Gate: `ffprobe` confirms 2048 × 1536, 30 fps, H.264, no audio, and the storyboard duration.

## Completion criteria

Report completion only when all are true:

- Every source cue appears exactly once and in order.
- Animation duration equals the final SRT end time.
- No future information appears early.
- Every scene uses a documented category appropriate to its meaning.
- The selected dark or light theme passes its contrast rules.
- Interactive and game-like scenes replay identically at the same timestamp.
- No subtitles or sentence-length text appear.
- All keyframe screenshots pass visual QA.
- A version snapshot exists.
- Standalone HTML and silent H.264 MP4 both exist.
