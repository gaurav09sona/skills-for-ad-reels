---
name: edit-premiere
description: Build synced, oriented vertical 1080x1920 reels LIVE in Adobe Premiere Pro 2026 — tighten raw footage into word-level jump-cuts (remove silences, filler words, flubbed retakes via verbatim transcript + forced alignment), add captions, stack b-roll options (grounded/generic designs, web images, screenshots, logos, news), add a background-removed subject cutout track, and optionally a per-beat STYLE demo (thirds / cutout / inset / design-band layouts auto-picked per beat). The Premiere analog of edit-kdenlive/edit-reels — instead of generating a project file it DRIVES a live Premiere session over the hetpatel-11 Premiere MCP (CEP bridge). Use when asked to "make a Premiere reel/video", build/cut/caption/b-roll/cutout a reel in Premiere, or generate per-beat style options in Premiere.
---

# edit-premiere

Premiere has no offline project-file format we generate; instead this skill **drives a live Premiere Pro
2026 session** through the **hetpatel-11 Adobe_Premiere_Pro MCP** (a CEP/ExtendScript bridge). All the
NLE-agnostic prep (sync, transcription, alignment, retake removal, b-roll fetch/render, RVM matting,
vision ranking) is **identical to edit-kdenlive** (scripts copied verbatim); only the NLE layer differs:
`premiere_nle.py` speaks JSON-RPC to the MCP, mirroring kdenlive_xml's Project/Track/Media API.

## Prerequisites (every session)
1. **Premiere Pro 2026 open** with a project, and the **CEP MCP Bridge panel started** (Window >
   Extensions). It writes `/tmp/premiere-mcp-bridge`. The bridge can freeze on modal dialogs.
2. The local **`~/src/Adobe_Premiere_Pro_MCP` must carry this skill's patches** (rebuilt with `npm run build`):
   - `set_clip_properties` emits **Position** (upstream advertised it but dropped it — without the patch
     ALL geometry breaks: upright V1, styles).
   - `set_footage_interpretation` threads **alphaUsage**.
   Reinstalling/updating the MCP reverts these — re-apply + `npm run build` (the Python client respawns
   `dist/` each run, so no restart needed).
3. Model venvs under `~/.cache/edit-reels` (see edit-kdenlive SKILL.md) + `ANTHROPIC_API_KEY` for the
   LLM/vision stages (retake removal, b-roll planning, design review, style ranking).

## One command
```
ANTHROPIC_API_KEY=... ~/.claude/skills/edit-premiere/make_reel_premiere.sh \
    "$BOOST_DATA/reels/2026-06-24/03" ["Reel 03"]
```
`$BOOST_DATA` is your media root (reels / `company_logos` / footage_library) — set it in a
gitignored `local.env` (copy `local.env.example`); the scripts auto-source it.
Runs sync → transcript/cut → b-roll → matte → (styles prep) → **compose live into a new Premiere
sequence "`<NAME> cut`"**. Stages cache + skip on re-run (FORCE=1 to redo). Toggles: `NO_BROLL=1`
`NO_MATTE=1` `NO_CAPTIONS=1` `NO_PROXY=1`. `STYLES=1` builds the per-beat auto-pick demo over black
(`STYLE_OPTS=N`, `DEMO_SEED=N`, `DEMO=0`, `DEMO_RANK=0`). Review in Premiere; export via File > Export or
a vertical 1080x1920 `.epr` (AME may be blocked in headless envs).

### Two-phase hand-edit (`PHASE=cut` → edit → `PHASE=resume`)
Build the cut, hand-tune it on the timeline, *then* layer everything on top (the default `PHASE=full` does
both at once):
```
PHASE=cut    make_reel_premiere.sh TAKE "Reel 03"   # sync+transcript+proxy → STRAIGHT cut, then STOP
#  ↳ hand-edit "Reel 03 cut" in Premiere (trim/delete/reorder), leave it ACTIVE
PHASE=resume make_reel_premiere.sh TAKE "Reel 03"   # b-roll/matte prep → add layers onto YOUR edit
```
- **Straight cut**: phase 1 is a plain cut — video on **V1**, audio aligned on **A1** (no J/L-cut). `LCUT=1`
  restores the staggered L-cut bed (full mode only); it's force-disabled in `cut` so A1 stays hand-editable.
- **Resume** attaches to the **active** edited sequence (`reuse_active`), re-reads the live V1 clips back
  into the `v1_clips` timing contract (`premiere_nle.rederive_v1_clips`: each live clip is matched to its
  original `keep_segments` segment by source-frame overlap, so the array stays **indexed by original
  segment**; deleted segments become zero-length sentinels that self-skip downstream), then stacks
  caption/b-roll/cutout/styles tracks **above** your edit (`_sync_track_counts` fixes the counters).
- **Captions** re-map from the edited clips by source-audio time (`caption_reel.caption_events_from_clips`),
  so they follow trims/deletes/reorders. The **cutout** follows too (it mirrors each clip's `src_in`).
- **Limitation**: b-roll/styles are beat-keyed (`bt["seg_first"..seg_last]` → segment index), so they follow
  trims + deletions + contiguous-block moves; a beat *split across a reorder* computes a non-positive slot
  and is **dropped** (never misplaced). Resume prints a warning when live-clip count ≠ cut-segment count.

### Beat model (stills vs designs)
`broll_segments.py` emits two transcript-derived beat tracks (both snapped to cut boundaries, never
mid-word): **still-beats** (~2s, `segments`) drive the one-per-beat image/logo/screenshot/news clips,
and **design-beats** (3–5s, `design_segments`) drive the animated designs — **one design per
design-beat** (no multi-beat spanning, so designs run 3–5s instead of long). `plan_broll.py` Pass A sees
both lists (+ the full transcript) and returns per-still-beat still sources + one+ designs per
design-beat (`beat` index, generic designs tile every design-beat); it writes `design_beats` into
`broll_plan.json`. Design **authoring** (`author_one`) and the **news-article judge** (`fetch_news.py`)
both receive the **full transcript** for broader context. `place_broll_premiere.py` /
`place_styles_premiere.py` resolve designs via `design_beats` (old `start_beat/end_beat` plans still
work via a fallback). Tune in `broll_segments.py`: `TARGET_S` (stills), `DESIGN_MIN_S`/`DESIGN_MAX_S`.

### Design style themes (`DESIGN_STYLE`)
The animated b-roll **designs** (the HTML/CSS/GSAP graphics Claude authors in `plan_broll.py`, rendered
by `render_designs.py`) come in selectable visual **themes**:
- `DESIGN_STYLE=default` (the original) — bold, modern, **kinetic** motion graphics, authored
  *transparent* (light elements over the talking head; dark gradient behind the opaque preview).
- `DESIGN_STYLE=classic` — the **`jakebeau_` brand** (JJJJound × classic-HTML), per the user's brand
  guide (`$BRAND_GUIDE` → the nearest `output/brand/brand-tokens.md`, or the baked-in spec). Solid **white sheet**, black ink, grey metadata, and **one rationed classic-web
  link-blue `#0000EE`** accent (palette: paper `#FFFFFF` / ink `#000000` / body `#0A0A0A` / stone
  `#8C8C8C` / rule `#E5E5E5` / link `#0000EE` — **no navy, no red, no color fills**). "Bold" = scale +
  weight + **stark inverted black panels**, never color. Heavy **lowercase Helvetica** for ONE hook,
  **Times** serif voice, **SF Mono** deadpan labels, left-aligned/ragged-right, 2px black slab rules,
  archival labels (`fig. 01`, dates `2026.06.25`), `jakebeau_` / `jb_` marks, finite blinking cursor.
  Draws its **own opaque white `#sheet`**, so it reads as a clean white card in the centre band (the
  speaker still shows top/bottom 25% — designs live in the 1080×960 band by architecture). To re-skin
  a brand change, keep this theme in sync with `output/brand/`.

**Styled-claude twin rows.** By default every `claude` design also gets a brand-styled (`classic`)
**twin**, so a reel carries BOTH the base claude design AND a brand-styled one — each as its own
transparent `.mov` + opaque `.mp4` row. `plan_broll.py` adds the twin after the design cap (re-authoring
the same concept/facts in the `classic` theme); `place_broll_premiere.py` routes `style=='classic'`
claude designs to two new option tracks **`styled-claude-mov` / `styled-claude-mp4`** (generic +
grounded collapse into this one pair). So the design rows are now: `gen-claude-{mov,mp4}` (base) +
`styled-claude-{mov,mp4}` (brand) + the hf/grounded rows. Doubles claude authoring/render cost —
`NO_STYLED_CLAUDE_TWIN=1` to skip; no-op when the base style is already `classic`. `verify_brand.py`
brand-checks the twins automatically (they're `style != default`).

The chosen style is stamped into `broll_plan.json` (top-level + per design) so `render_designs.py`
picks the right opaque background and `review_designs.py` uses the matching layout-fix prompt (it
preserves the white sheet instead of stripping it). **Switching styles** needs `FORCE=1` (full re-plan)
or, cheaper, re-author the cached plan's HTML only:
`BROLL_REAUTHOR_ONLY=1 DESIGN_STYLE=classic <wv>/python plan_broll.py … TAKE/broll` then
`render_designs.py` + `review_designs.py`. Add a theme by adding an entry to `SYSTEM_DESIGN_STYLE` /
`CSS_RULE` (plan_broll) + `OPAQUE_BG` (render_designs) + an optional fix-prompt (review_designs).

### Brand-compliance review (`verify_brand.py`)
A second design-review round that runs AFTER `render_designs.py` + the overlap review `review_designs.py`
and double-checks each **brand-styled** design (style != `default`) against the **brand guide**, with
**one revision iteration**. Two layers per design: (1) a **deterministic audit** (no API) scans the
HTML/CSS for hard brand breaks — off-palette/chromatic colors (anything not the palette + the one
`#0000EE`), gradients, drop/text shadows, rounded corners; (2) a **vision check** of the rendered final
frame vs the guide (palette/type/layout/mark/feel). Violations feed ONE brand-fix re-author (may
restyle, must preserve the message + white `#sheet`) → re-render → re-verify. `BRAND_REVIEW_MAX=2` is
the default (= one fix + a confirming re-check = one revision). Verdicts → `broll/brand_review.json`.
Self-skips when there are no brand designs; **deterministic audit only** when `ANTHROPIC_API_KEY` is
unset/out of credits (it reports but can't auto-fix). The guide is resolved from `$BRAND_GUIDE` → the
nearest `output/brand/brand-tokens.md` (walking up from the take/cwd) → a baked-in spec.

### Caption style (jakebeau_ brand)
Captions follow the same brand guide (`output/brand/`). The ASS style in `kdenlive_xml.py` is the
source: base text is **Times New Roman** white (the serif "voice" — *captions that talk*) with a 3px
black outline for legibility, no drop shadow. Emphasized **keywords** punch in the **Heavy Helvetica**
loud voice (`KEYWORD_FONT`/`KEYWORD_FONTSIZE`) — scale + weight only, white, **never color** (the
rationed `#0000EE` accent stays reserved for design bands; one loud thing per frame). Keep these in
sync with `output/brand/` on a brand change. (The flat-reel SRT track is unstyled — styled in
Premiere's caption panel; the ASS style drives the burned STYLE-demo overlays + the Kdenlive flow.)

**The live-reel caption track can't be styled from code — style it once by hand.** Premiere's scripting
DOM exposes **no caption styling/read API** (Adobe, Nov 2025: *"the Caption API is still under
construction… no API to access or modify caption properties"* — both ExtendScript and UXP; the bridge
confirms it in `tools/index.ts`). `create_caption_track` is **write-only from an SRT**, so the flat
caption track inherits Premiere's default look. Brand it with a **saved Track Style** (one-time):
1. Open a reel with captions; select one caption clip → **Essential Graphics → Edit**.
2. Set: **Times New Roman**, white fill `#FFFFFF`, **stroke** black `#000000` ~6–8px, **shadow off**,
   **background off**, size ~80–90px, position lower third.
3. **Track Style** dropdown → **Create Style…** → name `jakebeau_ captions`. Now pick it from the Track
   Style dropdown on any future reel's caption track — the whole track snaps to it.

It's **uniform** (no per-word Helvetica keyword punch — that survives only in the burned ASS/STYLE-overlay
path). MOGRT "title-clip" captions were evaluated and rejected: text injection only works on
After-Effects-exported MOGRTs (Premiere-native ones store opaque text tokens) and `trim_clip` can't
resize graphic clips — too fragile vs. the saved Track Style.

## Frame model (do not change)
Clip indices computed at **29.97** (== source/kdenlive) so reused timing math is byte-identical; the
Premiere sequence timebase is NTSC **30000/1001**, so `sec(frame)=frame*1001/30000` and Premiere snaps
to the frame (every placement read-back-verified). `v1_clips=[(position,src_in,length)]` (frames) is the
single timing contract every layer reads. **Sync:** when `sync.json ninja_skip_frames>0`, video src_in =
`round(a*fps)+skip`, audio src_in = `round(a*fps)`.

## Geometry (premiere_geom.py) — empirically nailed
Premiere `scale` is **native-pixel** (100 ⇒ 1 src px = 1 frame px) and `position` is **normalized**
(`px/1080, py/1920`, center 0.5,0.5; `_npos()` converts at the boundary). Crop runs before Motion. The
6 layouts (thirds/cutout/inset/contain/design/speaker) render correctly; design band is pixel-exact.

## Known Premiere/MCP limitations (vs edit-kdenlive)
- **No hideable options palette.** `toggle_track_visibility` only sets track *targeting* (a no-op for
  render). So STYLES delivers the **auto-pick demo over black**, not toggleable comparison bands
  (`STYLE_PALETTE=1` exists but is degraded). For real comparison, build per-style sequences.
- **STYLE captions are native SRT (centered).** ffmpeg ProRes-4444 caption overlays don't composite in
  Premiere (opaque black) though the RVM matte's identical-codec alpha does — unresolved quirk. So
  per-style caption *positioning* is lost (`STYLE_CAPTIONS=overlay` opts into it once cracked).
- **Export is async (AME) + preset-bound**, and often blocked in headless envs — prefer manual export or
  poll the output file.
- **No cross-track clip move**, no caption read-back, Motion not read-backable (validate via export_frame).
- CEP is deprecating ~Sept 2026 — `premiere_nle` is a thin seam, re-targetable to UXP later.

## Tracing the prompts (Langfuse) — optional, opt-in
Every LLM call in this skill — `plan_broll` (Pass A director, Pass B design-author, the fact-check
gate, the facts extractor), the `fetch_news` judge, and the `correct_takes` / `review_designs` /
`verify_brand` / `inset_crops` / `rank_styles` vision calls — is auto-instrumented to **Langfuse** so
you can SEE each prompt (full system + input + JSON output + tokens + cost + latency) and tune it. It's
a **no-op unless configured**: `lf_trace.py` returns immediately when `LANGFUSE_PUBLIC_KEY` is unset and
is fully exception-guarded, so it can never affect a normal build.
- **Enable:** `cp langfuse.env.example langfuse.env` and fill in the keys (gitignored).
  `make_reel_premiere.sh` auto-sources it and tags the whole build as ONE Langfuse **session**
  (`REEL_SESSION`), so the cross-process chain (plan_broll → fetch_news → review_designs → verify_brand
  → rank_styles) reads as a single clickable timeline, each stage tagged by script name.
- **How it works:** each LLM-calling script imports `lf_trace` once at the top; `init()` runs
  `AnthropicInstrumentor().instrument()` and adds an OTel SpanProcessor that stamps the session id on
  every span at start (thread-safe, so `plan_broll`'s parallel ThreadPoolExecutor design-author calls
  group too — a contextvar approach would miss them). Only the `whisperx-venv` needs `langfuse` +
  `opentelemetry-instrumentation-anthropic` (all LLM stages run there).
- **Self-hosted backend:** `~/langfuse-selfhost` (official docker-compose, web remapped to **:3001**
  because :3000 is in use). Manage: `cd ~/langfuse-selfhost && docker compose {ps,up -d,down,logs -f
  langfuse-web}`. UI http://localhost:3001 (org/project/keys + login auto-provisioned on first boot via
  `LANGFUSE_INIT_*` in `.env`). Switch to Langfuse Cloud by changing only `LANGFUSE_BASE_URL` + keys.
- **Tune loop:** capture real `(system,user)→output` rows from a build into a Langfuse **dataset**, edit
  a prompt (e.g. `SYSTEM_DESIGN_RULES` / `SYSTEM_A`), re-run the dataset, diff outputs side-by-side.

## Files
- `lf_trace.py` — opt-in Langfuse auto-instrumentation (no-op unless `LANGFUSE_PUBLIC_KEY` set);
  `langfuse.env(.example)` carries the keys (sourced by `make_reel_premiere.sh`).
- `premiere_nle.py` — MCP stdio client + Project/Track/Media (mirrors kdenlive_xml).
- `premiere_geom.py` — styles.py geometry → Premiere crop%/scale%/position.
- `build_cut_premiere.py` / `place_broll_premiere.py` / `place_subject_premiere.py` /
  `place_styles_premiere.py` / `compose_reel_premiere.py` / `make_reel_premiere.sh` — the NLE layer.
- `validate_styles.py` — STYLE-geometry go/no-go (renders the 4 layouts via export_frame).
- `verify_brand.py` — brand-compliance design review (one revision); shared NLE-agnostic (also in edit-kdenlive).
- All other scripts are the verbatim NLE-agnostic prep from edit-kdenlive.
