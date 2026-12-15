# Cue format

A markdown convention for writing narration scripts that compose cleanly into reels via this kit's recipes. Each `script.md` in a project is both the **author's narration script** (the words spoken aloud) and the **cue-sheet** the build pipeline reads to assemble the visuals.

The format isn't strictly machine-parsed — humans read it and write the build commands by hand — but the structure is regular enough that a `build_<project>.sh` script lines up with it 1-to-1 (see [Composition patterns](#composition-patterns) below).

## Why these blocks

Every cue in a documentary reel decomposes into two top-level blocks plus optional inline elements:

| Concern | Block / element | Kit recipe(s) used |
|---|---|---|
| What's on screen, in what order, for how long? | **Visual** (top-level block) | `ken_burns.sh`, `split_screen.sh`, `scale_canvas.sh`, `crossfade.sh` |
| What words does the narrator say? | **Narration** (top-level block) | `audio_attach.sh` (+ ffmpeg concat for multi-file with silence gap) |
| Short on-screen text (one line, plate style) | **Caption** (nested under a sub-clip inside Visual) | `caption_overlay.sh` |
| Long on-screen text that needs to wrap (quotes, source credits, dialogue) | **Subtitle** (nested under a sub-clip inside Visual) | `subtitle_burn.sh` |
| Citation / attribution / definition — non-narrated, smaller | **Footnote caption** (nested under a sub-clip inside Visual) | `caption_overlay.sh` (small font, positioned out of the way) |

Captions, subtitles, and footnote captions are **elements of Visual**, not separate cue-level blocks. Each one nests as a sub-bullet under the specific sub-clip it should appear over. This keeps caption ownership unambiguous: one sub-clip, one or more text elements that play during it.

> **Source credits are NOT script.md elements.** Provenance/license text is metadata, not narrative — it lives in a `assets/credits.tsv` ledger keyed by image filename and is applied automatically at build time. Keep script.md focused on flow and the words a human writes. See [Source credits](#source-credits) below.

Cues are independent — one cue's narration finishes, the next begins. Inter-cue transitions happen at the reel level via `crossfade.sh`'s `XFADE_DUR` and `PAD_BETWEEN`.

## Cue header

```
## Cue N — <short hook> (<mm:ss>–<mm:ss>)
```

- `N` is sequential (Cue 1, Cue 2, …). Skipped numbers are allowed; the chain in the build script just leaves them out.
- The hook is a 2–5-word handle (`The Zhao liaison`, `惠通桥 stakes`, `Hook: the plaque`) — never the full sentence.
- The mm:ss range is the cue's place in the **assembled reel**, including any cold-open offset. Update this after the build when the cue's actual duration is known — narration drives length, not the planned target.

## Block types

### Visual

A bullet list of sub-clips in play order. Each line describes one visual segment; any on-screen text for that segment nests as a sub-bullet:

```markdown
- **Visual:**
  - 0:00–0:07 — wide establishing: `assets/images/<file>` (push-in)
    - **Caption** (lower-third, last 3s): 1937 · 旧金山
  - 0:07–0:17 — close-up: `assets/images/<file>` (focal toward top-text)
  - 0:17–0:30 — held final frame: `assets/images/<file>`
    - **Subtitle** (bottom, full duration, font 32): Photo: U.S. Navy NHHC 80-G-418203, May 1937
```

The optional per-segment timestamps are a **planning aid only** — actual times come out of the build. Keep them rough; do not over-specify.

Common segment patterns:
- **Ken Burns on a still** → maps to `ken_burns.sh`. Mention focal / push direction when it matters ("push toward Chinese title", "tilt-up to sky").
- **Crossfade between two stills** → cue's sub-clips are listed in order; the build script crossfades them.
- **Split-screen of two stills/clips** → maps to `split_screen.sh`. Mark with `↔` between the two assets.
- **Archival video clip** → mention the file path; the build script handles scale + subtitle. For low-resolution archive video (240p, sub-HD scans), see [low-res-sources.md](low-res-sources.md) — `lowres_frame.sh` produces a cream-mount inset on solid black.
- **Slow-pan + spotlight** (long newspaper or document column with a payoff paragraph) → `text_spotlight.sh`. The image scrolls slowly past for context, then a feathered spotlight reveal lands on the target paragraph. Use only when there's a specific paragraph the cue is "about" — generic Ken Burns is right for everything else. Describe in `script.md` as: "tall narrow column, ~Ns: scaled to ~half canvas width, slow pan-down to the &lt;subject&gt; paragraph (~Ms at ~120 px/s), feathered spotlight fades in on the paragraph and holds." See [low-res-sources.md → Slow-pan + spotlight](low-res-sources.md#slow-pan--spotlight-on-long-text-imagery).
- **Static composite** (two stills on one held frame — masthead at top, content in the middle) → `static_composite.sh`. The "this is from X newspaper" attribution pattern. Describe in `script.md` as a sub-bullet with nested image references.
- **Transition note** ("fade away", "slide in from right") → free text; the implementer interprets.

Sub-clip-nested text elements (`**Caption**`, `**Subtitle**`, `**Footnote caption**`) carry their position and timing in canonical vocabulary — see [Captions and subtitles](#captions-and-subtitles) and [Footnote captions](#footnote-captions) below.

#### Motion vocabulary

The Ken Burns sub-clip is the most common pattern, and its prose qualifier ("slow push toward the bridge", "tilt up to sky") needs to compile deterministically to `ken_burns.sh` arguments. The vocabulary below is the blessed set — read these terms with fixed meanings rather than free interpretation. Anything outside this vocabulary is prose, and the implementer either picks a sensible default or asks the author before emitting.

**Motion verbs** (the `DIRECTION` argument):

| Prose | Compiles to | Notes |
|---|---|---|
| `push`, `push-in`, `zoom-in` | `zoom-in` | Window starts wide, ends tight. The default move; what "Ken Burns" most often means. |
| `pull`, `pull-back`, `pull-out`, `zoom-out` | `zoom-out` | Window starts tight, ends wide. Reveals context. |
| `pan left` / `pan right` | `pan-left` / `pan-right` | Horizontal pan at fixed zoom. Use on wide images that don't fit landscape framing. |
| `pan up`, `tilt up` | `pan-up` | Vertical pan ending at the top of the image. "Tilt" is the filmmaker's word for a vertical pan on a tripod; treated identically here. |
| `pan down`, `tilt down` | `pan-down` | Reverse of `pan-up`. |
| `hold`, `held`, `static` | `hold` | No animation. Use for beats where the visual should sit still inside a chain (e.g. a final frame the narration lands on). |

**Focal-point qualifiers** ("toward X"):

A push or pull with a focal qualifier ("push toward the eyes", "pull-back from the cockpit") becomes `zoom-in:fx,fy` or `zoom-out:fx,fy`. The implementer estimates `fx, fy ∈ [0..1]` from the image plus the subject description. When the subject is ambiguous, ask the author — don't silently pick a focal, since the wrong focal reads as drift.

| Prose | Approximate focal |
|---|---|
| `centered`, `centered push`, `toward middle` | `0.5, 0.5` (or no focal arg at all) |
| `toward the top`, `up`, `to top` | `0.5, ~0.2` |
| `toward the bottom` | `0.5, ~0.8` |
| `toward the left` / `right` | `~0.2, 0.5` / `~0.8, 0.5` |
| `toward <named subject>` (face, sign, plane, building, …) | Read the image and choose `fx, fy` over the subject; ask if uncertain |

**Intensity modifiers** (the `ZOOM` end-multiplier):

| Prose | Compiles to ZOOM | Feel |
|---|---|---|
| `subtle`, `slow`, *no modifier* | `1.15` (default) | Documentary baseline; barely perceptible. |
| `deliberate`, `clear push` | `1.3` | Noticeable — the viewer registers motion. |
| `punch-in`, `aggressive`, `hard push` | `1.5+` | Editorial emphasis; use sparingly. Loses impact if every cue uses it. |

**Compound moves**

A single sub-clip is one `ken_burns.sh` call, so single-sentence compounds map to one move:

- `zoom out and pan to top` → `zoom-out:0.5,0.0` (pull-back ending high in the frame).
- `slow push toward the upper-right` → `zoom-in:0.75,0.25`.

Genuinely sequential moves (`push in, hold, then pull back`) split into two or three sub-clips chained by the build script's crossfade. Don't try to compile two motions into one sub-clip.

**What's NOT in this vocabulary**

Inter-sub-clip transitions — `dissolve`, `cut`, `crossfade`, `fade to black` — are *not* per-sub-clip motion verbs. The build script always crossfades between sub-clips via `crossfade.sh`; you don't declare it per visual line. To customize the transition (longer fade, hard cut, padded gap), adjust `XFADE_DUR` / `PAD_BETWEEN` at the build-script level, not in `script.md`.

### Narration

```markdown
- **Narration:**
  - sound file: `assets/narration/Cue<N>.mp3`
  - 旁白 for reference only.
  > <line 1 — natural breath at end of each visual line>
  >
  > <paragraph break = longer pause for the visual to breathe>
  >
  > <line 3>
```

- The `sound file` line names the recorded narration. The build script reads from `assets/narration/`.
- **Audio format is up to the recorder.** Examples in this doc use `.mp3`, but `audio_attach.sh` passes the file to ffmpeg, which reads any common format: `.mp3`, `.m4a` (AAC, Apple Voice Memos default), `.wav`, `.flac`, etc. Pick whatever your recording tool emits — no conversion needed. Keep the chosen extension consistent across a project.
- The blockquote is the **author's reference text** — used to plan timing and check transcription. **The recipe doesn't read this** — only `audio_attach.sh` consuming the audio file does.
- Line breaks inside the blockquote = natural breaths. Blank-line paragraph breaks = longer pauses for visual beats (e.g. between two sub-clips of the same cue).
- Footnotes embedded in narration (`「滇缅路上中国军队……」[^333]`) use book-global numbering. Don't renumber.
- **Numerals in narration are written the way they're *read aloud*.** For CJK narration, spell **dates/years in Chinese numerals** so a reader (or TTS) says them correctly — a year is read digit-by-digit: `一九四一年四月十三日`, not `1941 年 4 月 13 日` (which invites the wrong "一千九百四十一" reading). Ordinal unit names follow standard written form too (`第十四航空队`, not `第 14 航空队`). This is a **narration-text** rule only — **on-screen captions/subtitles keep Arabic numerals** (`1941 年 4 月 · 白宫`), which read cleaner as a plate. (Bulk quantities like money/counts are unambiguous either way — author's choice, but stay consistent within a clip.)

**Multi-file narration with a silence gap** — when the script wants a paced beat inside one cue, list multiple files and the gap:

```markdown
- **Narration:**
  - sound files: `Cue4_A.mp3` and `Cue4_B.mp3` with 1-second silent gap
```

The build script concatenates them via ffmpeg's concat filter with a lavfi `anullsrc` silence between. See [Composition patterns → "Narration with a silence gap inside"](#narration-with-a-silence-gap-inside) below.

### Captions and subtitles

On-screen text that *isn't* spoken. Both nest as sub-bullets directly under the sub-clip they should appear over.

**`**Caption**`** — short plate-style text, no wrap. Maps to `caption_overlay.sh`. Use for names, labels, definitions, short attributions.

**`**Subtitle**`** — long text that needs to wrap across 2+ lines. Maps to `subtitle_burn.sh` (greedy word-wrap for Latin, per-character fallback for CJK without spaces). Use for quotes, dialogue, news clippings, multi-line source credits.

**Strict line format** (parser-friendly):

```markdown
  - <sub-clip line>
    - **Caption** (<position>, <timing>[, font <N>]): <text>
    - **Subtitle** (<position>, <timing>[, font <N>]): <text>
```

A single sub-clip may carry multiple captions/subtitles. They build in the order listed.

#### Canonical position vocabulary

`**Caption**` accepts (maps to `caption_overlay.sh`'s `POSITION` argument):

| Phrase | Maps to |
|---|---|
| `lower-third` | `lower-third` |
| `top-third` | `top-third` |
| `center` | `center` |
| `bottom-right` | `bottom-right` |
| `bottom-left` | `bottom-left` |

`**Subtitle**` accepts (maps to `subtitle_burn.sh`'s `POSITION` argument):

| Phrase | Maps to |
|---|---|
| `bottom` (default — subtitle convention) | `bottom` |
| `top` | `top` |
| `center` | `center` |

#### Canonical timing vocabulary

All timings are **relative to the sub-clip the caption nests under**, not to the cue:

| Phrase | Build script translation |
|---|---|
| `full duration` | `CAPTION_START` = small fade-in offset (~0.3s), `CAPTION_END` = sub-clip duration |
| `last <N>s` | `CAPTION_START` = sub-clip duration − N, `CAPTION_END` = sub-clip duration |
| `first <N>s` | `CAPTION_START` = 0 (or small fade offset), `CAPTION_END` = N |
| `from <A>s to <B>s` | `CAPTION_START` = A, `CAPTION_END` = B |

For `Subtitle`, the same vocabulary maps to subtitle_burn.sh's `START` and `END` positional args.

#### Optional font size

`font <N>` appended to the parens overrides the recipe default (caption_overlay default 56, subtitle_burn default 48).

```markdown
  - 1:03–1:13 — held frame: `assets/images/<file>`
    - **Caption** (center, first 3s, font 96): 罗伯特·尼尔 · 1914-1994
    - **Caption** (lower-third, from 3s to 8s): 罗伯特·尼尔
```

##### Size policy

Two cues in, the sizes have stabilized. Stick to these unless the cue has a specific reason to deviate — ad-hoc sizes accumulating across cues is the first sign of drift:

| Use | Element | Font | Notes |
|---|---|---|---|
| Name caption (person, place, scene label) | `Caption` | `56` (default) | Kit default — don't write `font 56` explicitly. |
| Hero name caption (large standalone reveal) | `Caption` | `96` | The rare "hero" moment — one name fills the frame. Use sparingly; loses impact if every cue has one. |
| Source / AP / archive credit | `Subtitle` | `32` | Smaller so the credit stays out of the way; reads as a footnote, not a label. |
| Long subtitle (quote, dialogue, multi-line text) | `Subtitle` | `36`–`40` | Bigger than the credit size for legibility, smaller than name captions so the wrapped lines don't dominate. `36` for CJK-heavy lines; `40` for Latin. |
| Footnote caption (small attribution / definition) | `Footnote caption` | `36` | Same band as long subtitles — they read at the same visual weight, which is intentional. |
| Important-footnote caption (on-screen, not skipped) | `Important-footnote caption` | `40` | Slightly heavier than a regular footnote because it's load-bearing context, not just attribution. |

If a new use emerges that doesn't fit any row, add it to this table when you ship the cue rather than picking a one-off size.

#### En dash gotcha

The kit's default font (`Songti.ttc` on macOS) renders U+2013 (en dash `–`) as a wide gap rather than a proper dash. **Use ASCII hyphen `-`** for year ranges and any other dash-like separator in caption text. The same applies to em dash U+2014 unless you've verified the font's glyph.

### Footnote captions

A footnote caption is a small on-screen credit, definition, or source attribution. Same `caption_overlay.sh` mechanics as a regular caption, just smaller font and usually shorter window. Two variants:

```markdown
  - <sub-clip line>
    - **Footnote caption** (top-third, last 3s): 飞虎队空中侦察报告来源：《惠通桥，改写中国抗战史》，人民网，2015年12月13日
    - **Important-footnote caption** (lower-third, last 4s, font 40): 龙云（1884-1962）：云南省政府主席，1927-1945 年间云南实际最高统治者
```

`**Important-footnote caption**` defaults to **author-reference only** unless explicit position + timing are given. To keep an Important-footnote off-screen (background context, fact-check only), use the skip marker:

```markdown
  - <sub-clip line>
    - just note, not to put in clip **Important-footnote caption:** <text>
```

The parser skips any sub-bullet that begins with `just note, not to put in clip` regardless of what follows.

### Source credits

A **source credit** is a persistent, x-small provenance line for an internet-sourced still — the video equivalent of the tiny attribution line at the bottom of a lecture slide. It is distinct from a Footnote caption: a footnote *describes* the image (what it is), a source credit *attributes* it (where it came from, under what license).

The credit is **derived, not declared** — you never type its text in script.md, and you never hand-maintain a second file. It has one authored home and one derived form:

**Author it in `sources.md`** (or a chapter `SOURCES.md`), inside a fenced ` ```tsv ` block — the *same file and same moment* you record where the asset came from. One line per still, `basename<TAB>credit text`:

````
```tsv
schall-von-bell-portrait.jpg	来源：维基共享资源 File:Adam Schall.jpg · 公有领域
shenwei-cannon-kangxi.jpg	来源：维基共享资源 File:神威无敌大将军铜炮.jpg · 摄影 Huanokinhejo · CC BY-SA 4.0
```
````

**The build derives `assets/credits.tsv` from that block** via `credits_sync.sh sources.md assets/credits.tsv`, run in preflight. So `credits.tsv` is a build artifact — regenerated every run (never stale), git-ignored, never hand-edited. Extraction reads a *code block*, not the prose table, so it can't be broken by Markdown-table quirks.

**Applying it — `source_credit.sh IN IMAGE OUT`.** In the build, route each still through it (typically the last overlay before `audio_attach`). It looks the credit up by `IMAGE`'s basename in the generated `credits.tsv` and burns it into the reserved **`credit`** strip. **If the still has no line in the `sources.md` block, the build FAILS** — that hard stop is the guarantee that an uncredited still never reaches the screen.

Rules the convention enforces:

- **Every internet-sourced still needs a line** — public-domain, self-made, and generated frames included (say so: `· 公有领域`, `· 自制`, `· 本项目生成`).
- **Credit style follows the source *type* — image vs document.** Two shapes:
  - **Images / photos / artworks / maps / artifacts** (a specific file pulled from an archive): the compact provenance line — `来源：<host/collection> File:<name> · <license>` (or in English, `Source: <host/collection> · <license>`).
  - **Documents & literature** (a book, a journal article, an archival paper, a spotlighted PDF passage — anything *authored*, with a title and a publication): a **Chicago-style footnote citation**, not the `来源：File:…` shape. Article: `Author, "Title," *Journal* vol, no. (Year): page.` Book: `Author, *Title* (City: Publisher, Year), page.` A quote a source is itself quoting: `Author, "Title," <locator>, quoting <Author, *Title* (Year), page>.` This is exactly the on-screen citation a [document-spotlight.md](document-spotlight.md) beat carries — the burned credit *is* the footnote.
- **Chicago italics + serif render automatically.** In the `tsv` credit, wrap the italicised parts — **journal names and book titles** — in `*asterisks*` (article titles stay in quotes, roman; author names roman). `source_credit.sh` routes by script: a credit containing **CJK renders in Songti with no italic** (image provenance lines); a **Latin/English credit renders in Times New Roman**, with the `*…*` spans in Times New Roman Italic — a proper academic-citation look. Fonts are overridable (`SRC_LATIN_FONT` / `SRC_LATIN_ITALIC_FONT`) and fall back to roman if absent. So keep document citations pure Latin (write `quoting`, not `引`) — a stray CJK char forces the whole line back to Songti.
- **CC BY-SA / CC BY assets MUST name the author** — `· 摄影 <author> · CC BY-SA X.X`. This satisfies the license *inline*, present even if a bibliography card is never built.
- **The `credit` strip is reserved for credits only.** It anchors *below* the lower-third / bottom-right band, so a credit never collides with a name caption or a footnote — even a long CC BY-SA line sits on its own row. (Do not place other captions there.)
- **Composite frames** (e.g. a split-screen of two portraits, or a subject | document side-by-side): key the credit on one panel's filename and write a **combined** credit on that line.
- **No provisional/verify flags on screen.** An asset whose provenance you haven't confirmed still needs a *usable* credit — attribute the source you have (host, collection, date), but do **not** burn "出处待核 / 授权待核 / TBD / verify" into the frame. Keep that flag where it belongs: a comment **outside** the ` ```tsv ` block in `sources.md`, and/or a note in `script.md`. The credit strip is finished-video text; the verify-before-release list is production metadata.
- **Never write a literal ` ```tsv ` fence in the *prose* of `sources.md`.** The extractor (and any tool that inserts credit lines) finds the block by that marker, so a second one in a sentence splits the file and silently drops lines. When you need to mention the block in a comment or paragraph, call it the `tsv` block with **single** backticks.

See [build-conventions.md](build-conventions.md) for how the build wires `source_credit.sh` into each beat.

## Asset paths

Three asset roots, all relative to the script's directory (the script lives in `episodes/<chapter>/<short>/script.md`):

| Path | Holds |
|---|---|
| `assets/images/` | Stills the visual block points at — jpegs, pngs, generated map PNGs |
| `assets/video/` | Archival or pre-shot mp4 clips |
| `assets/narration/` | Author-recorded or TTS narration mp3s, one per cue (or split with `_A`/`_B` for paced beats) |
| `assets/credits.tsv` | **Derived** source-credit ledger — regenerated from `sources.md`'s ` ```tsv ` block by `credits_sync.sh` each build (git-ignored, never hand-edited). See [Source credits](#source-credits) |

Generated artifacts (per-cue mp4s, intermediate scaled / subtitled mp4s, sidecar PNGs) live under `tmp/cues/` — not in `assets/`. The final reel lands in `output/`.

## Two example cues

### Simple (one image, one narration file, one inline caption)

```markdown
## Cue 3 — Temporal pivot: the 30-minute flight (0:23–0:38)

- **Visual:**
  - 0:23–0:28 — tilt from plaque up to sky: `assets/images/plaque_upper.jpg` → `assets/images/cue3_sky.jpg`
  - 0:28–0:38 — map insert: `assets/images/map_cue3.png` (push toward Huitong)
    - **Caption** (lower-third, full duration): 直线距离约160公里
- **Narration:**
  - sound file: `assets/narration/Cue3.mp3`
  - 旁白 for reference only.
  > 八十年前，此时此刻，这面石墙背后，是活的。
  >
  > 从这里往西南，如果驾驶一架P-40战斗机，大约三十分钟——就能飞到怒江上的一座桥。
```

Maps to: 3 sub-clips chained by `crossfade.sh` (`PAD_BETWEEN=0 XFADE_DUR=0.8`) → 1 `caption_overlay.sh` call on the map sub-clip with `CAPTION_START`/`CAPTION_END` covering its full duration → `audio_attach.sh` with the narration mp3.

### Complex (multi-file narration, multiple inline captions, a subtitle)

```markdown
## Cue 4 — 惠通桥 stakes

- **Visual:**
  - 惠通桥 historical photo: `assets/images/cue4_bridge_A.jpg` → `assets/images/cue4_bridge_B.jpg`
  - `assets/images/cue4_1942_ChinaAmy.jpg` → `assets/images/cue4-chinese-troops-crossing-bridge.jpg`
  - `assets/images/cue4_bridge_C.jpg` (held)
    - **Subtitle** (bottom, last 6s, font 36): 「滇缅路上中国军队零零落落，溃不成军。」
    - **Footnote caption** (top-third, last 3s, font 36): 飞虎队空中侦察报告来源：《惠通桥，改写中国抗战史》，人民网，2015年12月13日
- **Narration:**
  - sound files: `Cue4_A.mp3` and `Cue4_B.mp3` with 1-second silent gap
  - 旁白 for reference only.
  > 惠通桥，1935年建成——由新加坡华侨梁金山捐资。…
  >
  > 1942年5月，中国远征军第一次入缅作战失利，从缅甸撤退。飞虎队的空中侦察报告写道——
  >
  > 「滇缅路上中国军队零零落落，溃不成军。」[^333]
```

Maps to: 5 sub-clips chained by `crossfade.sh` → on the last (held) sub-clip, `subtitle_burn.sh` for the long quote in the last 6s + `caption_overlay.sh` for the footnote attribution in the last 3s → narration is concatenated `Cue4_A.mp3 + 1s lavfi silence + Cue4_B.mp3` → `audio_attach.sh`.

## Composition patterns

Recurring multi-cue patterns from real documentary builds. None of these are new recipes — they're standard ways the existing kit recipes fit together to realize a `script.md`.

### Narration-driven cue length

Size the visual to the narration, not the script's mm:ss target.

1. `ffprobe` the narration mp3 → audio duration `A`.
2. Plan sub-clip durations whose sum (after crossfade subtraction) ≈ `A + 1.0s` for breathing.
3. `crossfade.sh` (with `PAD_BETWEEN=0`) the sub-clips into `cue_NN_visual.mp4`.
4. `audio_attach.sh cue_NN_visual.mp4 narration.mp3 cue_NN.mp4` — auto lead-in resolves a small leading silence; trailing silence becomes a visual coda.

For a 4-segment cue with `XFADE_DUR=0.8s`: `sum(sub_durations) - 3 × 0.8 ≈ A + 1.0`.

### Narration with a silence gap inside

When the script says "with 1 second gap between A and B" (paced beats inside one cue), concat narration files via ffmpeg's concat filter with a lavfi silence between them. Watch for channel-layout mismatch — many TTS mp3s are mono, `anullsrc` defaults to stereo; force both into the same layout with `aformat`:

```sh
ffmpeg -y -i Cue_A.mp3 -f lavfi -t 1 -i "anullsrc=r=44100:cl=stereo" -i Cue_B.mp3 \
  -filter_complex "[0:a]aresample=44100,aformat=channel_layouts=stereo[a0];\
                    [1:a]aresample=44100[a1];\
                    [2:a]aresample=44100,aformat=channel_layouts=stereo[a2];\
                    [a0][a1][a2]concat=n=3:v=0:a=1[out]" \
  -map "[out]" -c:a libmp3lame -q:a 2 cue_NN_narration.mp3
```

Then `audio_attach.sh` against the concatenated file. Same pattern with `n=2` to bridge two clips with no gap.

### One narration spanning two visuals with a reveal

When `script.md` assigns the same narration file to two adjacent visual items (e.g. "sound file for the 2nd and 3rd visual items: `Cue3_B.mp3`"), the cleanest build is **one continuous video** with a visual transition partway through, not a hard cut between two sub-clips. A hard cut while a single narration is talking reads as a glitch; the alternative — crossfade between sub-clips — works visually but the kit's `crossfade.sh` does an `acrossfade` on audio that dips in the middle, breaking the narration line.

Pattern: build a single sub-clip whose duration is the full narration's length, with the second image fading in at the topic-change point. `static_composite.sh` does this directly with `MID_DELAY` and `MID_FADE`:

```sh
# 20s held frame; banner always visible; article fades in at t=10s over 1s.
MID_DELAY=10 MID_FADE=1 static_composite.sh c3bc_v.mp4 20 masthead.jpg article.jpg
audio_attach.sh c3bc_v.mp4 narration_for_both_halves.mp3 c3bc.mp4
```

For more complex transitions (e.g. one image scrolls out while another scrolls in), build the composite frame with a custom ffmpeg filter graph; the principle is the same — one sub-clip duration matches the narration, the visual change is a within-sub-clip fade/overlay timed to the narration's topic change.

### Mixed audio sources within one cue

When a cue has narration over images and then cuts to a video clip carrying its own dialogue (e.g. an archival film clip), **concat** the two parts — don't `crossfade.sh`. acrossfade between distinct audio sources sounds muddled. Pattern:

```sh
# Part 1: narration over Ken Burns clips
audio_attach.sh part1_visual.mp4 narration.mp3 part1.mp4

# Part 2: archival clip, scaled + subtitled, keep native dialogue
scale_canvas.sh archive.mp4 part2_scaled.mp4 1920x1080 30 pad-blur
subtitle_burn.sh part2_scaled.mp4 part2.mp4 3.5 18.5 "<dialogue translation>"

# Concat with re-encode so both parts land on the same codec/fps/layout
ffmpeg -y -i part1.mp4 -i part2.mp4 \
  -filter_complex "[0:v]fps=30,setpts=PTS-STARTPTS[v0];\
                    [0:a]asetpts=PTS-STARTPTS,aformat=sample_rates=44100:channel_layouts=stereo[a0];\
                    [1:v]fps=30,setpts=PTS-STARTPTS[v1];\
                    [1:a]asetpts=PTS-STARTPTS,aformat=sample_rates=44100:channel_layouts=stereo[a1];\
                    [v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -movflags +faststart cue_NN.mp4
```

The visual transition is a clean cut; the audio cut from narration to film dialogue reads as a deliberate scene change. Looks like an edit, not a glitch.

### Clip-level build script

For each clip, write a single `build_clip.sh` in the clip folder that:

1. Defines path constants (`KIT`, `A=assets`, `T=tmp/cues`, `S=stage/cues`, `N=$A/narration`, `OUT=output`).
2. Defines two helpers: `add_silence()` (mux silent stereo AAC onto a video-only clip so it satisfies `crossfade.sh`'s audio-stream invariant) and `kb()` (wraps `ken_burns.sh` + `add_silence`).
3. Builds each cue cue-by-cue: sub-clips → crossfade → captions (timed via `CAPTION_START` / `CAPTION_END`) → `audio_attach` narration → `$S/cueNN.mp4`.
4. Chains all per-cue mp4s into the clip output. If `script.md`'s `## Build` block declares `music:`, layers it via `music_bed.sh`; otherwise copies straight to `$OUT/clip.mp4`.

The script is idempotent (every ffmpeg uses `-y`), re-runnable, and self-documenting — the master record of how the clip was assembled. For chapter- and episode-level build scripts, see [workflow.md → Build levels and the music model](workflow.md#3-build-levels-and-the-music-model).

## Iteration discipline

- **Author the script first** — narration timing is the spine; everything else fits to it.
- **Build the cue with the actual narration mp3** — once the mp3 exists, `audio_attach.sh`'s auto lead-in resolves the breathing. Pick sub-clip durations whose sum (after crossfade subtraction) ≈ `narration_dur + 1s`.
- **Update mm:ss in the script header** after the cue is built and you know its real duration. Cue ranges shift down for everything after.
- **Don't bake into the script.md** any timing that's hard to recompute (e.g. "caption appears at 12.5s"). All caption timing is sub-clip-relative (`last 6s`, `first 3s`, `full duration`, `from 2s to 5s`) so the build re-derives absolute times as durations shift.
