# Workflow

The end-to-end pipeline for compiling storytelling videos with this kit. Designed to **scale from a single 2-minute clip to a 10-episode documentary series** — same toolkit, same patterns, more nesting at the top when the project gets bigger.

This doc is **modular**: each section below is self-contained. Read top-to-bottom for the full picture, or jump straight to the level you're working at.

The toolbox half of the kit is in [SKILL.md](../SKILL.md). The cue-format spec is in [cue-format.md](cue-format.md). This doc is the pipeline half — how recipes compose into something publishable.

---

## 1. The hierarchy

```
Series (the whole project)
  └─ Episode (1–2 hr each)
       └─ Chapter (10–20 min each)
            └─ Clip (2–3 min each)         ← the leaf workflow unit; one script.md per clip
                 └─ Cue (10–20 sec each)   ← a section inside script.md, not a folder
                      └─ Sub-clip          ← built from kit recipes (ken_burns, split_screen, etc.)
                           └─ Recipe       ← the bash scripts in kit/scripts/
```

**The seven levels in plain English:**

- **Series** — the whole project. The project root *is* the series; there's no separate `series/` folder.
- **Episode** — one installment (1–2 hr). Renders to `output/episode.mp4`.
- **Chapter** — a coherent section of an episode (10–20 min), defined by topic or structural beat. Renders to `output/chapter.mp4`.
- **Clip** — a tight 2–3 min unit with its own script, narration, and visuals. The leaf workflow unit; one `script.md` per clip. Renders to `output/clip.mp4`.
- **Cue** — a narrative beat within a clip (10–20 sec), made of several sub-clips chained by crossfade. Lives as a `## Cue N` section inside `script.md`, not as a folder.
- **Sub-clip** — one visual segment (a Ken Burns push on one still, a split-screen, a scaled archival clip). Built from one or two kit recipes.
- **Recipe** — the actual scripts in `kit/scripts/` (ken_burns.sh, caption_overlay.sh, etc.). The toolbox layer.

**Optional layers — skip what you don't need.** The pattern stays the same; the unused levels just drop out:

| Project shape | Levels used |
|---|---|
| Multi-episode series (e.g. 10 episodes, this doc's reference case) | series → episode → chapter → clip → cue |
| Single-episode documentary (1–2 hr standalone) | series-root → chapter → clip → cue (no episode layer) |
| Short documentary (10–20 min) | series-root → clip → cue (no episode, no chapter) |
| Single clip (2–3 min, social media) | just the leaf clip layout (kit's original scope) |

Skipping a level means dropping its folder + its build script, not renaming anything. The naming convention is consistent across project sizes, so authors moving between scales don't have to re-learn.

---

## 2. Folder layout

Canonical structure for a multi-episode series:

```
<series-root>/                         # the project root = the series
  CLAUDE.md                            # project-level Claude Code guidance
  README.md
  outline.md                           # series-level outline (free-form prose)

  episode01-<slug>/
    outline.md                         # episode-level outline + optional ## Build directives
    build_episode.sh                   # chains chapter.mp4s
    output/episode.mp4                 # final episode artifact

    chapter01-<slug>/
      outline.md                       # chapter outline + ## Build (chapter music declared here)
      assets/
        images/                        # chapter-shared images
        narration/                     # chapter-shared narration (rarely; usually per-clip)
        music/                         # chapter music file, e.g. chapter.mp3
        video/                         # chapter-shared archival video
      build_chapter.sh                 # chains clip.mp4s; layers chapter music if declared
      output/chapter.mp4               # final chapter artifact

      clip01-<slug>/
        script.md                      # cue-format spec for this clip + optional ## Build
        sources.md                     # asset provenance + license claims
        bibliography.txt               # end-card entries (optional)
        build_clip.sh                  # builds the clip (cues → chain → narration → optional music)
        tmp/cues/                      # throwaway sub-clip mp4s; safe to wipe
        stage/cues/                    # per-cue approved final mp4s; preserved between sessions
        output/clip.mp4                # final clip artifact (silent by default)

      clip02-<slug>/...

    chapter02-<slug>/...

  episode02-<slug>/...
```

**Naming conventions:**

- Lowercase, hyphen-separated: `episode01-china-mirror/`, `chapter02-1937-pivot/`, `clip01-cold-open/`.
- Numeric prefix, zero-padded to two digits, for clean lexical sort (`01`, `02`, ..., `10`).
- Slug after the number for memorability.
- **No spaces in any filename.** Spaces force quoting in every bash command and break pipelines.

**Assets are level-local; duplicate across siblings.**
Chapter-level `assets/` belongs to that chapter only. If Chapter 1 and Chapter 2 both use the same image, duplicate it. Sharing across siblings (a `_common/` folder) adds path complexity and breaks the "copy a chapter elsewhere and it still works" property. Duplicate until duplication actually hurts.

**Renders stay with their source level.**
Each level has its own `output/<artifact>.mp4`. Walking the tree, you can find a level's current render right next to its source. Cleaning is local: wipe `tmp/` for throwaways, leave `output/` alone unless rebuilding.

---

## 3. Build levels and the music model

### Three build scripts, one per non-leaf level

Build scripts are **per-project conventions, not shipped with the kit.** Each project writes its own at each level it uses. They're hand-edited (or generated by a project-local tool); the kit just provides the recipes they call.

| Level | Build script | What it does |
|---|---|---|
| Clip | `build_clip.sh` | Builds sub-clips from kit recipes (ken_burns, etc.), chains them into per-cue mp4s in `stage/cues/`, attaches narration via `audio_attach.sh`, optionally layers per-clip music. Output: `output/clip.mp4`. |
| Chapter | `build_chapter.sh` | Chains the chapter's `clip*.mp4` files with crossfade into `tmp/chapter_silent.mp4`, then layers chapter music if declared in `outline.md`. Output: `output/chapter.mp4`. |
| Episode | `build_episode.sh` | Chains the episode's `chapter*.mp4` files with crossfade (default `XFADE_DUR=1.5` for a deliberate chapter break — see §4 Episode). No music_bed by default — chapter music already provides the structural underscore. Output: `output/episode.mp4`. |

Series level has no build script. The series root is organizational; a multi-hour series master is rarely useful as a single file.

For the multi-cue assembly pattern inside `build_clip.sh` (per-cue blocks → crossfade chain → narration attach), and the music-line parsing convention shared across build scripts, see [build-conventions.md](build-conventions.md).

### Music as declarative metadata

Music is opted into by writing an entry in the relevant level's spec file. Absent entry = silent at that level.

**Chapter music** — declare in `chapter01-<slug>/outline.md`:

```markdown
## Build
- music: `assets/music/chapter.mp3`
```

`build_chapter.sh` reads this, chains the clip mp4s into `tmp/chapter_silent.mp4`, then runs `music_bed.sh tmp/chapter_silent.mp4 assets/music/chapter.mp3 output/chapter.mp4`. If no `## Build` block (or no `music:` line in it), `chapter_silent.mp4` is copied straight to `output/chapter.mp4`.

**Clip music** — declare in `clip01-<slug>/script.md`:

```markdown
## Build
- music: `assets/music/clip01_emphasis.mp3`

## Cue 1 — <hook> (0:00–0:08)
...
```

`build_clip.sh` reads this and layers the music against the assembled clip before writing `output/clip.mp4`. **Default is silent** at clip level — most clips opt out of music here and let chapter-level music carry the audio bed.

**Why declare in spec files instead of magic paths?** Consistency with the rest of the kit: narration mp3 paths are declared in `script.md`; asset paths are declared in `script.md`; music is the same shape of decision. Authors who want to grep every music decision across the tree can run `grep -rn "^- music:" .`.

### Episode-level music (intentionally minimal)

The kit doesn't model an episode-level music_bed because chapter music already provides structural underscore across the episode. If you need an episode opener stinger or end-of-episode music (over and above chapter music), invoke `music_bed.sh` manually against `output/episode.mp4` — that's an authoring choice outside the build pipeline.

---

## 4. Per-level modules

Each level has its own purpose, inputs, gate, and output. Read the one you're working at; the others are independent.

### Series

- **Purpose:** organize episodes; hold series-wide framing (outline, README, CLAUDE.md).
- **Inputs:** none built; human authoring only.
- **Outputs:** the project structure itself. No single "series mp4" by default.
- **Build:** none.
- **Gate:** the series outline is locked enough that each episode's scope is clear.

### Episode

- **Purpose:** assemble a 1–2 hr installment from chapters.
- **Inputs:** approved `chapter*.mp4` from each chapter folder.
- **Outputs:** `output/episode.mp4`.
- **Build:** `build_episode.sh` chains chapters with `crossfade.sh`. Default crossfade between chapters can be longer than between clips (e.g. `XFADE_DUR=1.5`) for a more deliberate chapter break feel.
- **Gate:** episode plays end-to-end; chapter pacing and transitions work; chapter music doesn't fight at chapter seams.

### Chapter

- **Purpose:** assemble a 10–20 min unit from clips, with optional chapter music layered.
- **Inputs:** approved `clip*.mp4` from each clip folder; optionally `assets/music/<file>.mp3` declared in `outline.md`.
- **Outputs:** `output/chapter.mp4`.
- **Build:** `build_chapter.sh` — chain clips with crossfade → intermediate `tmp/chapter_silent.mp4` → optional `music_bed.sh` → `output/chapter.mp4`.
- **Gate:** chapter plays end-to-end with music; transitions between clips feel right; music level doesn't fight narration.

### Clip

- **Purpose:** the cue-by-cue build (the kit's core work). Author's primary authoring surface is `script.md`.
- **Inputs:** stills/narration/video in `assets/` (typically chapter-level; sometimes a clip-only override); cue specs in `script.md`.
- **Outputs:** `output/clip.mp4` — silent by default; with clip music if declared.
- **Build:** `build_clip.sh` — for each cue: build sub-clips with kit recipes, crossfade them, layer captions, attach narration → `stage/cues/cueNN.mp4`. Then chain all cue mp4s into the clip output. Optionally layer clip music.
- **Gate per cue:** every cue is individually reviewed and approved (visual feel, caption timing, narration sync) before the clip-level chain runs. Don't skip ahead — drift in cue 3 only surfaces after you've chained 8 cues.

See [Composition patterns](cue-format.md#composition-patterns) in `cue-format.md` for the canonical recipe sequences inside `build_clip.sh` (narration-driven cue length, silence-gap concat, mixed audio sources). For the multi-cue bash assembly itself — helper functions, per-cue block structure, final crossfade chain — see [build-conventions.md](build-conventions.md).

### Cue

- **Purpose:** a 10–20 sec narrative beat. Several sub-clips chained by crossfade, narration on top, captions where relevant.
- **Inputs:** a `## Cue N` section in `script.md` (Visual + Narration blocks per [cue-format.md](cue-format.md)).
- **Outputs:** `stage/cues/cueNN.mp4` — the per-cue artifact.
- **Build:** a chunk of `build_clip.sh`. Per-cue sequence: sub-clips → `crossfade.sh` → captions via `caption_overlay.sh` / `subtitle_burn.sh` → narration via `audio_attach.sh`.
- **Gate:** the cue is reviewed in isolation before getting chained into the clip.

### Sub-clip

- **Purpose:** one visual segment — typically one ken_burns invocation, a split_screen, or a scaled archival clip.
- **Inputs:** an image, a video, or both.
- **Outputs:** a single mp4 in `tmp/cues/`.
- **Build:** one or two kit recipe invocations.
- **Gate:** none — sub-clips are evaluated as part of the cue, not individually.

### Recipe

The toolbox layer. See [SKILL.md](../SKILL.md). Recipes are independent; they don't know about the hierarchy above them.

---

## 5. Authoring discipline

**Top-down authoring; bottom-up building.**

You author from the top: series outline → episode outlines → chapter outlines → clip `script.md`s. The author picks slugs, lays out the structural beats, decides where music goes.

You build from the bottom: clips render first, then chapters chain clips, then episodes chain chapters. Each level has a review gate.

### The per-level review gate

- Approve each **cue** before letting `build_clip.sh` chain it into the clip.
- Approve each **clip** before letting `build_chapter.sh` chain it into the chapter.
- Approve each **chapter** before letting `build_episode.sh` chain it into the episode.
- Approve each **episode** before publishing.

A problem at level N compounds at every level above. A pacing issue in cue 3 of clip 2 of chapter 5 of episode 7 means re-rendering five layers up if you only catch it at the final episode review.

### When to skip levels

| You're building | Layers to use |
|---|---|
| Multi-episode series | All five (series-root → episode → chapter → clip → cue) |
| Standalone 1–2 hr doc | Drop Episode. Project root contains chapters directly. |
| 10–20 min short doc | Drop Episode + Chapter. Project root contains clips directly. |
| 2–3 min social clip | Just the leaf clip layout. |

Skipping is mechanical — drop the folder, drop the build script. Naming stays consistent.

### When to opt into / out of music

- **Series-wide theme** — declare in the opening clip's `script.md` (and possibly the closing clip's). Bookends, not a continuous bed.
- **Per-chapter underscore** — declare in `chapter*/outline.md`. The most common opt-in; provides structural mood across multiple clips.
- **Per-clip emphasis** — declare in `clip*/script.md`. Use sparingly — picks a single clip out of a chapter for emotional weight; will layer over chapter music if both are present.
- **Silence as a choice** — just don't declare music at any level. Powerful for narration-heavy or dialogue-heavy sections; lets the voice carry the audio.

---

## 6. Working with an AI collaborator

The kit is designed to be driven by Claude Code (or any AI coding agent) with a human author keeping editorial control. The cc/author split holds at every level:

| Concern | AI | Author |
|---|---|---|
| Mechanical kit invocations (ken_burns, crossfade, music_bed) | ✓ | |
| Structural file ops (`build_*.sh` edits, file moves, gitignore) | ✓ | |
| Outline drafting (series, episode, chapter) | drafts | rewrites |
| Public-domain sourcing from open archives (LoC, Wikimedia, archive.org) | ✓ | |
| Specialist sourcing (paid archives, language-gated, in-person scans) | | ✓ |
| Narration recording | | ✓ |
| Visual taste (motion feel, caption land, music level) | describes | judges |
| Editorial calls (trim cue, swap music, reorder clips, restructure chapter) | suggests | decides |
| Per-level approval gates | reports status | gives green light |
| Publish | | ✓ |

Solo authors do all columns. With AI collaboration, push mechanical and high-throughput work to the AI; keep taste, editorial, specialist sourcing, and approval gates with the human. The kit's recipes are designed so AI invocations are unambiguous (positional args, env-var knobs, deterministic outputs); review happens at the per-level artifact boundaries (`stage/cues/cueNN.mp4`, `output/clip.mp4`, `output/chapter.mp4`, `output/episode.mp4`).

---

## Scope note

This workflow targets **storytelling videos compiled from stills + narration + music** — the kit's current sweet spot, focused on informal documentary. The hierarchy in §1 scales from single-clip projects up to 10-episode series; everything between just uses different subsets of the levels.

For **raw-footage editing** (vlog cutdowns, screen recordings, social reframing, interview cutdowns, motion graphics, AI-generated narration / music / b-roll), see the companion `video-editing` skill, which covers that distinct workflow. The two skills don't overlap — different source materials. See the README's "Related skills" section for how to use both together when a project needs both.
