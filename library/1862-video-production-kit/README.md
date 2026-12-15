# video-production-kit

A **toolbox and pipeline** for compiling storytelling videos from still images, narration, and music. Designed as a [Claude Code](https://claude.com/claude-code) skill — usable two ways:

1. **As a toolbox** — call individual recipes directly (`scripts/ken_burns.sh`, `scripts/caption_overlay.sh`, etc.) for one-off video work. No project structure required; each recipe is independent and copy-paste-able.
2. **As a pipeline** — bootstrap a full video project with `tools/init_project.sh`, follow the cue-format spec, and let the kit's workflow scale you from a single 2-min clip to a 10-episode documentary series.

The kit was built by working a real example end-to-end: a ~33-second opening montage of historical photographs of China, with Chinese narration, captions, music bed, and animated title/closing cards. The recipes and workflow that fell out of that work are reusable across any project of the same shape.

**Current focus:** informal documentary built from stills + narration + music — Ken Burns motion on photographs, animated title/closing cards, captioned archival images, narrated cue chains, music beds. The same shape applies to any storytelling video whose source material is stills + voice + score.

## Worked example

For a complete, end-to-end example built entirely with this kit, see **[AIeditor · Flying Tigers](https://github.com/nidmgh/AIeditor_flyingTigerOverview)** — a ~9m44s WWII documentary chapter (title → 4 clips → end card), published for study and research. Clone it beside this kit and run the build scripts to see the full stills→video pipeline in action: Ken Burns motion, lower-third / corner captions, Pillow subtitle plates, document spotlight reveals, low-res archive framing, a Star-Wars crawl, crossfade chaining, and a windowed music bed.

## Requirements

- **ffmpeg** + **ffprobe** (any modern build with `libx264` and `aac`). On macOS: `brew install ffmpeg`.
- **Python 3** with **Pillow** for text rendering (caption / title / closing cards): `pip3 install --user Pillow`.
- **bash** 3.2+ (works on default macOS).

The default Chinese font is `/System/Library/Fonts/Supplemental/Songti.ttc` (macOS-only). On Linux or to use a different face, override via the `CAPTION_FONT`, `TITLE_FONT`, or `SUB_FONT` env vars.

## Quick start

### Pipeline mode — bootstrap a new project

```sh
bash tools/init_project.sh hump-airlift-1942 chapter "The Hump Airlift, 1942"
cd hump-airlift-1942/chapter01-example/clip01-example
bash build_clip.sh
open output/clip.mp4   # macOS preview
```

`<scope>` is one of `clip | chapter | episode` — see [SKILL.md → Start a new project](SKILL.md#start-a-new-project) for the duration → scope mapping. The init script creates the canonical folder tree from [references/workflow.md](references/workflow.md), copies templates, drops in a placeholder image + silent narration so the example clip builds out of the box, and runs `git init`. Then replace the example folders with your real cues and assets.

### Toolbox mode — invoke a recipe directly

You don't have to bootstrap a project to use the kit. Each recipe in `scripts/` is independent and works anywhere — no folder structure, no init, no commitment to the larger workflow:

```sh
# Animate a still image with a Ken Burns zoom toward a focal point
scripts/ken_burns.sh photo.jpg out.mp4 6 zoom-in:0.5,0.4 1920x1080 30 crop 1.4

# Burn a lower-third caption onto a clip
scripts/caption_overlay.sh out.mp4 "1850 · California" captioned.mp4

# Attach narration with a lead-in beat and small trailing pad
scripts/audio_attach.sh captioned.mp4 narration.mp3 narrated.mp4

# Chain multiple clips with crossfades, add a background music bed
scripts/crossfade.sh a_narrated.mp4 b_narrated.mp4 c_narrated.mp4 reel.mp4
scripts/music_bed.sh reel.mp4 score.mp3 final.mp4
```

Use toolbox mode when you just want a Ken Burns clip, a captioned image, or a quick crossfade chain. See [SKILL.md](SKILL.md) for the full recipe catalog with arguments and edge-case notes.

## Recipes

| Recipe | Purpose |
|---|---|
| `image_prep.sh` | Crop image to target AR around a focal point (e.g. vertical photo → 16:9) |
| `ken_burns.sh` | Animate still image with zoom / pan (incl. `pan-up`, `pan-down`, `hold`), focal-point, optional blurred-fill background. `KB_PRESCALE_W` env var caps the internal pre-scale (default 8000) for huge sources that would otherwise OOM |
| `title_card.sh` | Animated opening title with optional Ken Burns backdrop |
| `closing_card.sh` | Locked closing title (`fade-up` or `image-reveal` style) |
| `caption_overlay.sh` | Static caption — full-width plate (lower-third / top-third / center), text-sized corner plate (`bottom-right` / `bottom-left`), or reserved `credit` strip below the lower-third band; time-window with `CAPTION_START` / `CAPTION_END` for kinetic captions |
| `caption_wrap.sh` | Multi-line, word-wrapped caption plate — the wrapping sibling of `caption_overlay.sh`; honors `\n`, free vertical placement (`Y_FRAC`) so plates stack, `center` / `right` / `left` anchor, preserves source audio (e.g. a `split_screen` finale footnote) |
| `credits_sync.sh` | Regenerate the source-credit ledger `assets/credits.tsv` from a SOURCES.md ` ```tsv ` block — one authored home for credit text, derived (never hand-edited) ledger for the build. Run in preflight before `source_credit.sh` |
| `source_credit.sh` | Burn an internet-sourced still's provenance credit (looked up by image basename in `credits.tsv`) into the reserved `credit` strip — **fails the build if the still has no credit**, so an uncredited source can't reach the screen |
| `subtitle_burn.sh` | Single timed subtitle line with start / end window, edge fades — chain calls for multiple lines |
| `srt_burn.sh` | Burn every cue from an SRT in one re-encode (per-cue PNG plates, edge fades) — ~10× faster than chaining `subtitle_burn` |
| `yt_caption_fetch.sh` | Fetch a YouTube video's auto-captions as an SRT (translation source); wraps `yt-dlp --write-auto-sub` |
| `bibliography_card.sh` | Multi-line citation / credit end card with a semi-transparent text plate so credits stay legible over textured backdrops (period photos, newspaper clippings) |
| `crawl.sh` | Star Wars–style receding text crawl over a starfield (silent — layer audio after) |
| `static_composite.sh` | Compose two stills into one held frame (masthead pinned top + article centered below) — the "from X newspaper" attribution pattern, optional delayed mid reveal |
| `lowres_frame.sh` | Cream-mounted inset-on-black framing for sub-720p archive footage — reads as a curated archive photo, not a stretched broadcast |
| `image_overlay.sh` | Float logos / stills over a clip as rounded cards, each with its own time window (`img@START-END`) and size — `:safe` (inside a non-essential band like the crowd) or `:large` (near-full-frame, small margin all round), never distorted; back-to-back cards crossfade. Keeps the clip's length and audio; built for vertical shorts |
| `spotlight.sh` | Feathered spotlight on a region during a time window — dim surroundings, highlight a person / paragraph / map area on any clip |
| `text_spotlight.sh` | Slow pan down a long text column, then feathered spotlight on the target paragraph — the newspaper-reveal pattern |
| `split_screen.sh` | Two sources side-by-side (image or video either side), configurable gutter, `cover` or `contain` fit |
| `trim_window.sh` | Frame-accurate in / out sub-clip extraction |
| `scale_canvas.sh` | Normalize a clip to target resolution / fps with `letterbox`, `cover`, or `pad-blur` fit |
| `audio_attach.sh` | Attach narration / sound to silent video; audio stream length matches video |
| `crossfade.sh` | Chain N clips with crossfade transitions and configurable per-cut padding |
| `music_bed.sh` | Mix background music under existing audio with fade-in / fade-out |

[references/](references/) holds the pipeline doc and recipe-internals deep-dives:

- `workflow.md` — end-to-end pipeline (Phase 0 author → Phase 5 publish); the canonical entry point when starting a new project
- `cue-format.md` — markdown convention for authoring `script.md` cue-sheets that compose 1-to-1 onto this kit's recipes; also the home of the Composition patterns playbook
- `ffmpeg-zoompan.md` — focal-point math, AR-fit, pan, jitter
- `ffmpeg-text-rendering.md` — drawtext vs PIL + overlay decision matrix

For multi-cue documentary assembly — narration-driven cue length, narration with silence gaps, mixed-audio-source concat (vs crossfade), reel-level master build script — see the **Composition patterns** section in [references/cue-format.md](references/cue-format.md#composition-patterns).

## Setup

### As a Claude Code skill (user-level install)

```sh
mkdir -p ~/.claude/skills/
cp -r . ~/.claude/skills/video-production-kit/
```

Claude Code reads `SKILL.md` and exposes the kit when your prompt matches its descriptions. Both modes work after install: Claude can invoke recipes directly when you ask for one (toolbox mode), and `tools/init_project.sh` becomes discoverable when you describe a new video project (pipeline mode).

### For local development (sibling-repo layout)

If you're contributing to the kit (or want both the kit and your projects in the same directory tree for fast iteration):

```
~/work/
  video-production-kit/        # the kit source (this repo)
  hump-airlift-1942/           # your project, created by init_project.sh
```

`tools/init_project.sh` derives its absolute path from its own location and bakes that into each new project's `.claude/skills/video-production-kit/` symlink. The symlink approach means projects always reach the canonical kit source — convenient for iterating on both at once. Moving either repo silently breaks the symlink; document this in your project's `CLAUDE.md` if you ever do.

### Optional: install the video-editing skill alongside

If you'll be doing raw-footage editing in addition to documentary compilation, install the companion `video-editing` skill from the [ECC marketplace](https://github.com/everett-ai/ecc). The two skills are complementary and don't overlap — see [Working with the video-editing skill](#working-with-the-video-editing-skill) below for what each covers, when to use which, and how to chain them together.

## Working with the video-editing skill

The `video-editing` skill (third-party, in the ECC marketplace) covers a different shape of video work — raw-footage editing and AI-asset generation. The two skills are complementary, not overlapping. Many projects benefit from both installed, used in different lanes.

### Capability comparison

| Capability | video-production-kit (this kit) | video-editing |
|---|---|---|
| Source material | Prepared stills + narration + music | Raw recordings (camera footage, screen captures, interviews) |
| Ken Burns motion on stills | ✓ (`ken_burns.sh`) | — |
| Documentary cards (title, closing, bibliography) | ✓ | — |
| Cue-format authoring (script.md → cue chains) | ✓ | — |
| Project bootstrap + hierarchy (clip → chapter → episode) | ✓ (`init_project.sh`) | — |
| Per-level review gates + per-clip / per-chapter builds | ✓ | — |
| Raw-footage cutting (transcript → edit decision list → ffmpeg cuts) | — | ✓ |
| Audio normalization, proxy generation, scene/silence detection | — | ✓ |
| Programmable composition (overlays, motion graphics, animated charts) | — | ✓ (Remotion) |
| AI-generated narration (TTS) | — | ✓ (ElevenLabs) |
| AI-generated music / SFX / b-roll | — | ✓ (fal.ai) |
| Social-media reframing (16:9 ↔ 9:16 ↔ 1:1) for finished videos | partial (`image_prep.sh` for stills only) | ✓ (full video reframe) |

### When to use which

| If your source material is… | Use |
|---|---|
| Stills + recorded narration + music files (documentary from archives) | This kit |
| Raw camera footage, screen recordings, or long interviews you need to cut down | video-editing |
| Stills + AI-generated narration (TTS) + AI music | video-editing for the generation → this kit for compilation (chain via mp4 outputs) |
| A vlog, tutorial, or demo video that needs structured cuts, overlays, animations | video-editing |
| A multi-episode documentary series with hand-recorded narration | This kit (the hierarchy + cue-format are designed for this scale) |
| A short for social media (TikTok / Reels) compiled from photos | This kit (use `init_project.sh <name> clip`) |
| A short for social media reframed from existing horizontal video | video-editing |

### Chain pattern — using both together

When a project has both raw footage and documentary-style inserts, chain the two skills through `output/` mp4 files. The boundary is always an mp4 — neither skill knows or cares which other tool produced its inputs.

**Example:** an interview-driven episode with archival photo segments interleaved between interview chunks.

1. **video-editing handles the raw interview footage.** Cut down 2 hours of interview tape into 5 structured segments (~3 min each) — `interview_seg01.mp4`, ..., `interview_seg05.mp4`.

2. **This kit handles the archival photo inserts.** For each interview break, build a corresponding documentary insert from period photos + narration. Use `init_project.sh hump-inserts clip` to bootstrap, or invoke recipes directly for one-offs. Outputs: `insert01.mp4`, ..., `insertN.mp4`.

3. **Chain everything together** with this kit's `crossfade.sh`:

   ```sh
   scripts/crossfade.sh \
     insert01.mp4 interview_seg01.mp4 \
     insert02.mp4 interview_seg02.mp4 \
     insert03.mp4 interview_seg03.mp4 \
     ... \
     episode.mp4
   ```

If the two skills produce different canvas dimensions or framerates, normalize the outlier with `scripts/scale_canvas.sh` before chaining. The kit's audio-length-equals-video invariant means both skills' outputs slot in cleanly as long as each segment has its audio properly attached.

This pattern keeps each skill in its lane: video-editing for cutting raw footage; this kit for documentary compilation; both contribute mp4s to the final chain. Don't try to do raw-footage cutting with this kit's recipes (the kit assumes prepared assets, not raw captures), and don't try to compile narrated documentary chains with video-editing (it lacks the cue-format spec, the per-level hierarchy, and the documentary cards).

## Conventions

- Scripts are `#!/usr/bin/env bash` with `set -euo pipefail`.
- All arguments are positional; less-common knobs are env vars (e.g. `XFADE_DUR`, `PAD_BETWEEN`, `CAPTION_FONT`).
- Errors go to stderr; stdout is the output file path or nothing.
- Recipes are independent — no shared library, no config files. Copy any one script out of the kit and it works.
- Producers ship clips whose audio stream duration matches the video stream duration, so chained tools can trust them.

## Test assets

This repo does **not** ship third-party media (historical photos, copyrighted music, narration tracks) — bring your own. Put images under `assets_sample/images/`, audio under `assets_sample/narrative/` and `assets_sample/background_sound/`, and generated artifacts go to `./tmp/` and `./output/` (both gitignored).

The kit does ship two tiny synthetic placeholders at `tools/templates/assets/` (a gray jpg with "Placeholder" text + a 5-sec silent stereo mp3) that `init_project.sh` copies into new projects so the example clip builds out of the box. No third-party content.

## License

[MIT](LICENSE).
