# Build conventions

How per-project `build_*.sh` scripts compose the kit's recipes into clip / chapter / episode artifacts. Read alongside [workflow.md](workflow.md) (which describes *what* each level is) and [cue-format.md](cue-format.md) (which describes the `script.md` grammar).

**Build scripts are per-project, not shipped with the kit.** `tools/init_project.sh` seeds a starting `build_clip.sh` / `build_chapter.sh` / `build_episode.sh` per scope. You evolve them as the project grows. This doc describes the conventions those evolved scripts should follow so the artifacts at each level remain compatible with the next level up.

---

## 1. Multi-cue `build_clip.sh` pattern

The seeded template builds the single placeholder cue. Real clips have N cues, each made of multiple sub-clips. The shape that scales:

### Skeleton

```bash
#!/usr/bin/env bash
set -euo pipefail

KIT="<path-to-kit>"   # baked by init_project.sh from its own location
A="assets"
T="tmp/cues"          # throwaway per-sub-clip mp4s
S="stage/cues"        # per-cue approved mp4s (review-gated)
OUT="output"

mkdir -p "$T" "$S" "$OUT"

# 1. Helper functions (optional but recommended for clips with many sub-clips)
# 2. One block per cue: build sub-clips → caption each → crossfade chain
#                       → audio_attach narration → stage/cues/cueNN.mp4
# 3. Final crossfade chain across all cues → output/clip.mp4
# 4. Optional clip-level music_bed (declared in script.md ## Build)
```

### Helper functions

Pull repeated sub-clip recipes into helpers so each cue block stays scannable. Two common ones:

```bash
# kb IMAGE BASE DURATION DIRECTION
#   Ken Burns push/zoom into $T/$BASE.mp4 (with silence muxed so crossfade.sh
#   sees an audio stream — see "Silent sub-clips" below).
kb() {
  local img="$1" base="$2" dur="$3" dir="$4"
  local vid="$T/${base}_v.mp4"
  "$KIT/scripts/ken_burns.sh" "$img" "$vid" "$dur" "$dir" 1920x1080 30 crop
  add_silence "$vid" "$T/${base}.mp4"
  rm -f "$vid"
}

# add_silence IN OUT — mux a silent stereo AAC track of exactly IN's duration.
add_silence() {
  local in="$1" out="$2" dur
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$in")
  ffmpeg -y -loglevel error -i "$in" \
    -f lavfi -t "$dur" -i "anullsrc=channel_layout=stereo:sample_rate=44100" \
    -c:v copy -c:a aac -b:a 128k -shortest -movflags +faststart "$out"
}
```

### Per-cue block

One block per `## Cue N` section in `script.md`. The sub-clip durations should sum to *slightly more* than the narration duration so the chain has tail headroom for crossfades.

```bash
# ---------------------------------------------------------------------------
# Cue 1 — <hook> (narration: clip01_Cue1.m4a, 31.1s)
#   Sub-clip budget: 11 + 11 + 12 = 34s; minus 2 × 0.8s crossfade = 32.4s
#   visual, narration 31.1s + ~1.3s tail.
# ---------------------------------------------------------------------------
kb "$A/images/cue01-shot1.jpg" cue01_s1 11 zoom-in
CAPTION_START=7 CAPTION_END=11 "$KIT/scripts/caption_overlay.sh" \
  "$T/cue01_s1.mp4" "Lower-third caption" "$T/cue01_s1c.mp4" lower-third

kb "$A/images/cue01-shot2.jpg" cue01_s2 11 pan-up
"$KIT/scripts/caption_overlay.sh" \
  "$T/cue01_s2.mp4" "Bottom-right footnote" "$T/cue01_s2c.mp4" bottom-right 0.5 36

kb "$A/images/cue01-shot3.jpg" cue01_s3 12 zoom-in
cp "$T/cue01_s3.mp4" "$T/cue01_s3c.mp4"   # no caption on this sub-clip

"$KIT/scripts/crossfade.sh" \
  "$T/cue01_s1c.mp4" "$T/cue01_s2c.mp4" "$T/cue01_s3c.mp4" "$T/cue01_visual.mp4"

"$KIT/scripts/audio_attach.sh" \
  "$T/cue01_visual.mp4" "$A/narration/clip01_Cue1.m4a" "$S/cue01.mp4"
```

Repeat the same shape for `cue02`, `cue03`, ..., each producing `$S/cueNN.mp4`.

### Source credits (enforced)

Every internet-sourced still must carry a provenance credit. Credit text is authored once in `sources.md` (a fenced ` ```tsv ` block); the build regenerates `assets/credits.tsv` from it with `credits_sync.sh` in preflight (derived artifact — git-ignored, never hand-edited, can't go stale). Then route each still through `source_credit.sh`, which looks the credit up by the image's basename and burns it into the reserved `credit` strip. **A still with no line in `sources.md` fails the build** — that's the guarantee credits are never forgotten.

```bash
# preflight (once per build): regenerate the ledger from the authored source
"$KIT/scripts/credits_sync.sh" sources.md "$A/credits.tsv"   # or ../assets/SOURCES.md
```

Slot it as the last overlay on a sub-clip, before the crossfade/attach:

```bash
kb "$A/images/cue01-shot1.jpg" cue01_s1 11 zoom-in
"$KIT/scripts/caption_overlay.sh" \
  "$T/cue01_s1.mp4" "Lower-third caption" "$T/cue01_s1c.mp4" lower-third
"$KIT/scripts/source_credit.sh" \
  "$T/cue01_s1c.mp4" "$A/images/cue01-shot1.jpg" "$T/cue01_s1cc.mp4"   # → credits.tsv
```

A clip that reuses one credit line a lot can wrap the call in a one-line `srccred` helper (see the FlyingTigers `clip02 build_clip.sh`). See [cue-format.md → Source credits](cue-format.md#source-credits) for the ledger format and the CC BY-SA author rule.

### Final chain

```bash
"$KIT/scripts/crossfade.sh" \
  "$S/cue01.mp4" "$S/cue02.mp4" "$S/cue03.mp4" "$OUT/clip.mp4"
```

Single-cue clips skip this and `cp` the lone stage file to `output/clip.mp4` instead.

### Silent sub-clips

`crossfade.sh` uses `acrossfade`, which assumes every input has an audio stream. Bare `ken_burns.sh` output is video-only. Three resolutions:

1. **`add_silence` per sub-clip** (used above) — explicit, debuggable, works for any combination.
2. **Skip silence and attach narration after the crossfade** (per-cue chain has no audio until `audio_attach`) — works because `audio_attach.sh` writes a fresh audio track at cue length. Cleaner when every sub-clip is silent anyway.
3. **Pad existing audio with `apad`** — for sub-clips that *do* carry audio (e.g. an archival video clip via `scale_canvas.sh`). The CLAUDE.md invariant requires audio duration = video duration; honor it at the sub-clip level.

Pick one approach per cue and stay consistent.

---

## 2. Music-line parsing convention

Music is declared as a single grep-able line at the relevant level's spec file. Build scripts read it with an identical sed extraction.

### Where to declare

| Music level | Spec file | Read by |
|---|---|---|
| Clip music | `clip*/script.md` under a `## Build` block | `build_clip.sh` |
| Chapter music | `chapter*/outline.md` under a `## Build` block | `build_chapter.sh` |
| Episode music | not modeled (chapter music carries) | — |

Line format:

```markdown
## Build
- music: `assets/music/<file>.mp3`
```

### Parsing snippet

Both `build_clip.sh` and `build_chapter.sh` use the same extraction. Keep them identical so behavior stays predictable:

```bash
MUSIC=$(grep -E '^- music:' <spec-file> 2>/dev/null \
        | head -1 \
        | sed -E 's/^- music:[[:space:]]*`?([^`]+)`?$/\1/' || true)
if [ -n "${MUSIC:-}" ] && [ -f "$MUSIC" ]; then
  "$KIT/scripts/music_bed.sh" <input.mp4> "$MUSIC" <output.mp4>
fi
```

The pattern matches `^- music:` at line start, so a commented-out template line (`<!-- - music: ... -->`) is not picked up.

### Path constraints

- **No spaces in music file paths.** The no-spaces rule in CLAUDE.md applies project-wide; it also means the bash-quoting around `$MUSIC` doesn't need to be defensive.
- **Music file lives under the same level's `assets/music/`.** Don't reach across siblings. Duplicate the file into the second chapter rather than sharing.

### Extending the convention

If you add new music behaviors (ducked under narration, fade-in at 0:30, two stacked tracks), keep the `^- <key>: \`path\`` shape and extend the spec lines:

```markdown
## Build
- music: `assets/music/chapter.mp3`
- music-fade-in: 30
- music-duck: -8dB
```

Match each new key in the same grep+sed pattern in your build script. The convention stays project-grep-able with `grep -rn "^- music" .`.

---

## 3. Chapter and episode build scripts

These are largely unchanged from the seeded templates because chaining clip/chapter outputs is uniform.

### `build_chapter.sh`

- Discover `clip*/output/clip.mp4` in lexical sort order.
- `crossfade.sh` them into `tmp/chapter_silent.mp4` (or `cp` if single clip).
- Apply chapter music via the §2 parsing pattern, otherwise `cp` to `output/chapter.mp4`.

### `build_episode.sh`

- Discover `chapter*/output/chapter.mp4` in lexical sort order.
- `crossfade.sh` with `XFADE_DUR=1.5` (longer than clip-to-clip default) for deliberate chapter transitions.
- No music layer by default.

Both scripts warn on missing nested artifacts rather than failing the whole run, so a partial build is visible: "Warning: clip03-foo/output/clip.mp4 not found; run build_clip.sh in clip03-foo/ first".

---

## 4. Where artifacts go

| Path | Lifetime | Committed |
|---|---|---|
| `tmp/cues/*.mp4` | Throwaway per-sub-clip; safe to wipe anytime | No |
| `stage/cues/cueNN.mp4` | Per-cue approved artifact; preserved between sessions | No (large media) |
| `output/clip.mp4` | The clip-level deliverable | No (large media) |
| `output/chapter.mp4` | The chapter-level deliverable | No (large media) |
| `output/episode.mp4` | The episode-level deliverable | No (large media) |

Every level keeps its own `tmp/` and `output/` next to its source files — cleaning is local. The seeded `.gitignore` covers `tmp/`, `stage/`, and `output/` recursively.

---

## 5. Per-level review gate

Build scripts don't enforce the review gate; you do, by re-running the next level up only after eyeballing the current level's artifact.

- Cue: review `stage/cues/cueNN.mp4` before rerunning `build_clip.sh` to chain it.
- Clip: review `output/clip.mp4` before rerunning `build_chapter.sh`.
- Chapter: review `output/chapter.mp4` before rerunning `build_episode.sh`.
- Episode: review `output/episode.mp4` before publishing.

A pacing problem at cue 3 compounds at every level above. Catch it at the lowest level it surfaces.
