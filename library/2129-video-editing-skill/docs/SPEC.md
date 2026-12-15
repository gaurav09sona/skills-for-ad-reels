# video-editing-skill — Specification

Status: agreed with the owner on 2026-10-25 (6 rounds of Q&A). This file is the source of truth for
architecture decisions. Change it deliberately, not as a side effect.

## 1. Goal

A public Claude skill that turns raw footage into finished, professional videos with Claude Opus
doing the editing judgement and motion graphics, and CapCut as the editable hand-off. The skill
should do the best possible job on its own; Higgsfield is an optional power-up.

## 2. Decisions

| Area | Decision |
|---|---|
| Architecture | **Hybrid**: Claude renders `final.mp4` itself (FFmpeg + its own motion graphics) AND writes the same edit as an editable CapCut project. The MP4 never depends on CapCut working. |
| CapCut target | CapCut desktop (international). Verified build: 9.6.0.4097 (Windows). Plaintext drafts, nested `Timelines/` layout. Draft writes are seeded from a blank project created by the user's own CapCut (calibration), never from a shipped template. |
| CapCut Pro | Varies per project: per-project flag filters Pro-only resources. |
| Screen control | Support both Claude Code Desktop built-in computer use and Windows-MCP (CLI). Detect what the session has. |
| Formats | Short-form vertical, long-form YouTube, ads/client promos, faceless/animated. |
| Languages | English, Bangla, mixed (Banglish) — Bangla-capable fonts and shaping are mandatory. |
| Transcription | Ask per project: local Whisper (default offline engine) or ElevenLabs Scribe (optional, needs key). |
| Autonomy | Storyboard approval by default; "auto"/"batch" skips approval. |
| Motion graphics | All engines: HyperFrames (HTML/GSAP), Remotion (React), FFmpeg/Python (PIL), SVG. Claude picks per job or mixes. |
| Higgsfield | Optional. Uses: AI B-roll, images/stills, VFX/hero shots, faceless scenes. Always show a credit estimate and wait for approval before spending. |
| Pinterest | Via Claude in Chrome. Both modes: (1) ideas + private mood boards (default) and (3) download-and-use. Every downloaded asset is logged with its source URL (provenance log). Light, human-like browsing only. |
| Assets | Own library (indexed), CapCut built-in library (screen control), generated (Claude-made SVG/HTML/shader visuals, procedural SFX, Higgsfield). No stock APIs in v1. |
| Styles | Brand kits (multi-client), creator style cloning, named aesthetic presets, learn-from-my-edits (diff the user's CapCut changes). |
| Packaging | All of: Python CLI (primary), our own MCP server (same engine), screen-control recipes, optional VectCutAPI backend (the Atx-Guy idea with corrected parameter mapping). |
| Distribution | Public. `git clone` only. Updates via `git pull`. Personalisation lives in git-ignored `personal/` inside the skill folder; runtime never edits tracked files. |
| OS | Windows first; macOS later (keep OS-specific code behind one module). |
| Extras v1 | Long-to-shorts clipping, auto-reframe, thumbnails + post copy, AI voiceover / voice clone, plus everything in section 6. |
| Build | Everything at once; test with public Creative-Commons sample clips. |
| Licence | MIT for this repo. Remotion has its own licence (free for individuals / companies of 3 or fewer people) — documented, never bundled. |

## 3. Research facts that shaped the design (Oct 2026)

- CapCut has no official editing API or MCP. All community tools write draft files.
- CapCut 10.x reportedly rejects tool-written drafts; 8.7–9.3 accept drafts seeded from an
  app-created project. Installed 9.6.0.4097 writes plaintext JSON (`version` 360000,
  `new_version` "189.0.0") with root files mirrored in `Timelines/<timeline_id>/`
  (`draft_content.json`, `template-2.tmp`, `.bak`), plus `Timelines/project.json`
  (`main_timeline_id`) and the store index `root_meta_info.json`.
- Draft files embed `device_id` and `mac_address` → never ship drafts; calibrate per user.
- Atx-Guy/capcut-mcp-server: thin TS wrapper over VectCutAPI; wrong endpoint (`/add_keyframe` vs
  `/add_video_keyframe`) and wrong params (`effect_name`/`effect_type`, `sticker_url`/`sticker_id`,
  `srt_content`/`srt`; position/scale/animation/fade silently ignored). Not ported as-is.
- Claude Code CLI computer use is macOS-only; on Windows use Claude Code Desktop or Windows-MCP.
- Higgsfield for Claude Code: `npm i -g @higgsfield/cli` → `higgsfield auth login` →
  `npx skills add higgsfield-ai/skills`; hosted MCP `https://mcp.higgsfield.ai/mcp`. Uses plan
  credits; generated clips are silent, up to 15 s.
- CapCut alpha-video import support is build-dependent → probe once per install
  (ProRes 4444 / WebM alpha), fall back to green-screen + chroma key.
- Owner hardware: no CUDA. Local Whisper must run CPU int8; FFmpeg can use Intel QSV.

## 4. Pipeline

```
footage/ ─► probe ─► transcribe (whisper|scribe, word timestamps)
        ─► pack (takes_packed.md: phrases, pauses, fillers, retake hints)
        ─► Claude edit plan ─► edit.json (single source of truth: the timeline)
        ─► storyboard.html (frames + transcript + caption/MG/B-roll notes) ─► user approval
        ─► assets: motion graphics renders, B-roll, SFX, music, Higgsfield, Pinterest
        ─► render final.mp4 (FFmpeg)      ─► QA (frames at every cut, audio pops, loudness, safe zones)
        ─► CapCut project from edit.json  ─► open in CapCut (optional screen-control export)
        ─► learn-from-edits (diff user's CapCut changes → style profile)
```

## 5. Repository layout

```
SKILL.md              entry point (workflow + routing to references)
README.md             public install / update guide
references/           progressive-disclosure docs Claude loads on demand
scripts/vedit/        Python engine + CLI (`vedit ...`), uv-managed
mg/                   motion graphics engines and templates (hyperframes, remotion, html renderer)
presets/              shipped aesthetic presets (tracked)
templates/            storyboard HTML etc.
mcp/                  MCP server over the same engine
setup/                install / doctor / update scripts
personal/             GIT-IGNORED per-user data (config, brand kits, styles, learned prefs,
                      CapCut calibration, asset index, keys, project registry)
docs/                 this spec and design notes
```

## 6. Implementation status (2026-10-26)

Verified on the owner's machine (Windows 11, CapCut 9.6.0.4097):
- CapCut round trip: seed calibration → generated project (3 clips, transition, zoom keyframes,
  title, captions incl. Bangla, ducked music with fades) listed and opened in the CapCut 9.6 editor.
  Canvas ratio must be written explicitly ("original" follows the first clip).
- CapCut text size calibrated: `CAPCUT_TEXT_SIZE_PER_FRAC = 160` (105 rendered at ~0.66x).
- CapCut ignores WM_CLOSE in the editor; close uses Alt+F4 only after verifying CapCut owns the
  foreground (input guard: never type/click into the user's window).
- FFmpeg render: karaoke captions, Bangla shaping (libass/HarfBuzz), dissolve via handles, blurred
  contain background. `drawtext` without fontfile segfaults on the gyan build (fontconfig) → Pillow.
- MG renderer: frame-accurate capture with real alpha (ProRes 4444 / VP9 / green key). Parallel workers
  need one browser per worker (background tabs never produce frames) and no rAF waits.
- `mcp` 2.x renamed FastMCP → MCPServer (both supported).

End-to-end test (public-domain CDC interview, 4:43, 16:9 → 31 s 9:16 short): transcribe (whisper
base.en, 72 s) → pack → keeps → face-tracked reframe (YuNet) → captions → 7 graphics + 4 procedural
SFX → storyboard → render (h264_qsv, 62 s) → QA 0 issues (-13.9 LUFS, -1.15 dBTP) → CapCut project
(46 editable captions, 16 keyframes, 7 layers) → diff = no changes. Bugs found and fixed on the way:
faster-whisper/PyAV API drift (feed samples), OpenCV 5 dropped Haar (YuNet), overlays extending the
video length, captions past the end, source title cards/fades at cut boundaries (new QA check).

Open items:
- `vedit capcut probe-alpha` project created; visual verdict (prores/webm/chroma) pending user check.
- Bangla glyphs inside CapCut text (default font fallback) not yet visually confirmed.
- macOS paths prepared in `paths.py`; untested.

## 7. Feature inventory (v1)

Core editing: silence and filler removal, bad-take / retake selection, J/L cuts, 30 ms audio
crossfades at cuts, punch-in zooms, hook-first restructuring, pacing by style profile.
Captions: word-level animated captions (karaoke highlight, 1–3 word chunks, sentence mode), Bangla
shaping, emoji/keyword emphasis, SRT/VTT export, translation (bn⇄en).
Motion graphics: titles, lower thirds, kinetic typography, callouts/arrows, counters, lists,
quote cards, progress bars, CTAs/end screens, logo stings, charts, SVG illustrations, shaders.
Audio: denoise, loudness normalisation per platform, music ducking, beat detection, SFX design
(library + procedural whoosh/pop/riser/impact/click).
Visual: colour grade presets/LUTs, B-roll placement, background removal hooks, safe-zone checks.
Extras: long-to-shorts clipping, auto-reframe (face tracking), thumbnails, titles/descriptions/
hashtags, AI voiceover / voice clone (ElevenLabs), batch mode ("a week of reels"), multi-ratio
exports, chapters, multicam sync by audio.

## 8. v2 (agreed 2026-10-28, built in phases on branch `v2`)

Owner's direction: unlock the full potential of Opus 5.5 as director; dynamic and hybrid, not fixed
pipelines; standalone free core, everything paid or proprietary optional. Full plan:
`~/.claude/plans/lovely-crafting-pearl.md` (owner's machine).

| Area | Decision |
|---|---|
| Philosophy | Director layer: capability discovery, route planning, mixing, custom code, verify, learn |
| Modes | Plan (default, Studio first), Step-by-step (stage approvals), Auto; Execute needs approval |
| Studio | Claude Artifact only (one per owner, projects as db collections), live preview only, all edit tools, in-page Claude (`sample`), Send to Claude (comments), live link via `host:vedit` MCP in the Claude desktop app |
| Hand-offs | CapCut asked at intake; DaVinci (free import package, Studio live, screen control, learn), Premiere/FCP/any NLE, LosslessCut (phase 3) |
| Web AI | Owner's logged-in services (Gemini, ChatGPT, Canva, Firefly, Ideogram, ...) used opportunistically with provenance; never log in; ask before credits/bulk |
| VFX / 3D | Three.js, Blender (installed: 5.2), Fusion (Studio), Higgsfield; tracking, cutout, depth (phase 4, built 2026-11-04) |
| Sound / eyes | earshot full (kits + ears), claude-real-video watching, speakers, memory, link ingest (phase 2) |
| Writing pass | English only (from blader/humanizer MIT rules; humanizer-cli was a malware lure, not used) |
| Learning | Studio decisions, editor diffs, chat rules, route outcomes, YouTube analytics (phase 5, built 2026-11-04) |
| Animation | animate's drawing kit and 7 styles (MIT, adapted) for inserts, whole shorts, histories and product reels; its beat map, measured QA and music made in code for every edit (phase 6, built 2026-11-05) |

### Phase 1 status (2026-10-28): standalone core, director layer, modes, Studio

Built: config v2 (+ migration), add-on registry, ask-first resumable model downloads (exit 3 =
needs_download), capability map (engine + session records + outcomes), route planner
(`presets/routes.json`), modes + approval gate (`vedit render` final refuses in plan/step until
approved), edit model v2 (anchors that follow re-cuts, enabled flags, CustomFX, knobs, revision,
word-keyed caption fixes/emphasis/emoji, `from_words`), knob baking (`bake()` used by render, QA,
CapCut, storyboard, Studio), the op language (`ops.py`, mirrored in `studio/js/ops.js`), suggestion
cards and creative directions, custom FX (python overlay/audio/source, ffmpeg hooks, html) + `fxkit`,
personal templates/FX/techniques, self-extension with vetting (`vedit tools vet/add`), personal
extensions, learning (events, profile, rules), Studio engine (proxies, sprites, peaks, docs, apply,
revert history), local Studio server, MCP live-link tools, the Studio web app.

Verified on the owner's machine:
- `tests/test_v2.py`: 22/22, including Python vs JS parity of ops + bake (clips, overlays, audio,
  duration, knobs, fixes, all 46 caption chunks).
- Headless Studio (`tests/studio_smoke.mjs` on `vedit studio-local`): loads, plays proxies with
  reframe keys, live karaoke captions and live template graphics, transcript cut applied through the
  engine (rev +1), pace knob shortens the edit, no horizontal scroll at phone width, clean console.
- Studio published as a private artifact; previews uploaded (mp4/jpg/json; the asset store rejects mp3,
  so audio previews are AAC .mp4); 8 db docs written atomically and read back.
- `vedit doctor` READY with CapCut optional; found Blender 5.2 installed.

### Phase 2 status (2026-10-31): senses and smart sourcing

Built: `sound.py` (earshot kits rendered in an isolated venv, built-in synth kit as the standalone
fallback, cue proposal from the edit, placement on sync points with role offsets, anchors, take rotation,
min gaps, levels against the music bed or the voice through numpy K-weighting, music stop-downs in the
renderer and the Studio, sync check through earshot's model-free detector, ears in QA when installed),
`earshot_bridge.py`, `watch.py` + `crv_bridge.py` (claude-real-video frames/dedup in place, timestamped
grids, native fallback, speaker diarization with ask-first models, multicam by speaker with audio sync,
footage memory in SQLite FTS5 trigram, link fetch with captions and provenance), Whisper no-speech gate,
`--engine subs` transcripts, `writing.py` (English writing pass + video text formats), `sources/`
(Openverse, Wikimedia, Pexels, Pixabay; licence flags; credits), `inbox.py` (Downloads pickup with
provenance and duplicate check; vtracer vectorize), routes updated, Studio "Pin sound" chooser by kit
role, references audio/sourcing/webai/watching/writing (pinterest.md folded into sourcing.md).

Verified on the owner's machine:
- `tests/test_phase2.py --render --net`: 26/26 (placement lands on cues, anchored effects follow a
  re-cut, Python == Studio JS stop-downs, preview render heard on its cues, subtitles, writing, licences,
  inbox, memory, multicam merge, Wikimedia search + download). `tests/test_v2.py` still 22/22.
- earshot launch/crisp kits render without torch (64-72 takes, ~2-4 min once, then cached); in a real
  render 5/6 effects answered within 40 ms (median 11 ms); the one buried pop is flagged by QA.
- Watching the 4:43 E2E source: 179 frames kept of 284, photo inserts and crossfades caught.
- Two-voice dialogue (Windows voices): 2 speakers, every line attributed correctly; multicam with a
  1.3 s offset angle synced exactly and the render transcribes back word for word.
- Headless Studio with kit sounds + music: loads, plays, clean console; Pin sound adds an anchored
  kit effect (rev +1).

Waiting on the owner: ears download (~1.3 GB), the logged-in browser probe + one Gemini image through the
inbox, Canva background removal on one image. Openverse's image API returned 504 for every client during
testing (their outage; audio search worked earlier the same day).

### Phase 3 status (2026-10-31): hand-offs

Built: `exports/` (one neutral hand-off timeline from edit.json: tracks without overlaps, zoom and
reframe paths as scale/position keyframes, loops laid end to end, markers for what a timeline cannot
hold), `fcpxml.py` (native FCPXML 1.10 + reader), `otio.py` + `otio_bridge.py` (OpenTimelineIO in an
isolated venv: .otio, FCP7 XML for Premiere, CMX EDL, Kdenlive; reads any of them back), `mlt.py`
(native Shotcut MLT + reader), `package.py` (ProRes 4444 graphics, styled caption/title layers with real
alpha by black/white difference matting, stems from the renderer's own mix chain, the grade as a 33-point
.cube through a Hald CLUT, SRT, README per editor, handoff.json), `diff.py` (learn from re-exports, median
head/tail trims, `--apply-cuts`), `resolve/` (Studio live import through the scripting API in a child
process, add-only with read-back; screen import for the free edition), `llc.py` (.llc with a JSON5 reader,
LosslessCut HTTP API on our own config dir), `lossless.py` (native smart cut: re-encoded head/tail, whole
GOPs copied via the segment muxer, exact piece durations, sample-exact audio; keyframe and accurate modes;
merge, split, chapters, selects; `render --lossless`), `cutlist.py` (csv, YouTube chapters, llc, srt and
the timeline formats, both ways), `Marker` in edit.json (anchored, chapters/to-dos), Execute writes the
hand-offs picked at intake (`vedit handoffs`).

Verified on the owner's machine (`tests/test_phase3.py --full --apps`: 38/38; test_v2 22/22, test_phase2
22/22 offline):
- FCPXML valid against Apple's FCPXML 1.10 DTD; storyline and connected clips read back to the frame.
- OTIO, Premiere XML, EDL and Kdenlive read back through OpenTimelineIO with the same cut.
- Model geometry vs the vedit render: SSIM 0.97. LUT vs the FFmpeg grade: SSIM 0.996, 1.5/255 mean diff.
- Stems sample-identical in length; styled caption layer composites exactly like the burned captions.
- Smart cut on H.264 with B-frames and a 3 s GOP: 397/397 frames, 45 % copied bit for bit, every frame
  SSIM >= 0.98 against the source (mean 0.997), even timestamps across joins.
- Shotcut 26.9.27's melt renders our MLT like vedit (framing, zoom path, graphics, LUT; SSIM 0.81-0.95
  above the captions between two different renderers). The first run caught a real bug (producer filter
  ranges), fixed.
- LosslessCut 3.70.2 opened our .llc, exported both named segments through its HTTP API, and its own
  re-saved .llc (JSON5) read back.
- Not testable here: DaVinci Resolve (not installed) and Premiere/Final Cut imports; marked untested.

### ffmpeg-skill port (agreed 2026-10-31, built 2026-11-01)

Hybrid port of kajisho5/ffmpeg-skill (MIT): HDR/Dolby Vision to SDR, Log detection, VFR guard and device
notes in probe/render; delivery presets, size targets, compliance checks, SSIM compare, repair in
QA/export; clean-up and time FX (stabilize, denoise, deinterlace, redact/delogo, straighten, cropdetect,
360 reframe, speed ramps, freeze, reverse, loop, smooth slow motion); audio (drift-corrected sync, gate,
compressor, limiter, widen, 5.1 downmix, speech-aware silence, filler removal); extras (grid,
audiogram/waveform, Ken Burns stills, batch with caching, HTML report); its working rules (fixed end-of-job
report, never overwrite originals, dry-run plans). Its gotchas and device notes go into references.

Built: `footage.py` (per-source analysis on project init: PQ/HLG/Dolby Vision, BT.2020 SDR, BT.601 matrix,
Log by signalstats, interlacing, frame timing by packets, black bars, device; one input chain used by
render segments, b-roll, Studio proxies and frozen frames: deinterlace, tone map (zscale, mobius, 100-nit
reference white), gamut/matrix conversion, camera LUT), renders tagged BT.709 in the filter graph;
`delivery.py` (platform table with specs and safe zones, PASS/WARN/FAIL checks split into format and
judgement rows, export presets with fit pad/crop/blur, measured two-pass loudnorm that never lifts
ambience, two-pass size targets, SSIM/PSNR compare, repair, safe-zone frames; QA checks
`output.platform`); `fx.py` (clip fields rendered at decode: redact, src_crop, 360 projection, two-pass
vidstab, denoise, reverse, smooth slow motion; edit operations for speed ramps and freeze frames;
one-off `vedit fix` tools that never overwrite); `audiotools.py` (multi-window drift-corrected sync with
a weighted line fit, recorder replacement by resampling, gate/compressor/limiter/widen in
`output.audio`, downmix, extract, speech-aware rough cut); `extras.py` (grid, audiogram/waveform, Ken
Burns stills, cached parallel batch, HTML report); smart cut falls back to accurate cuts on variable frame
rate and open-GOP streams; `render --dry-run`; the end-of-job report and never-overwrite rules in SKILL.md;
references footage, delivery, cleanup (+ audio, extras, workflow).

Verified (`tests/test_port.py`: 50/50; test_v2 22/22, test_phase2 --render 24/24, test_phase3 35/35):
- HDR -> SDR: tone-mapped PQ is 4x closer to the SDR original than the raw decode (mean diff 21 vs 95),
  HLG likewise; an HDR b-roll in a real render comes out saturated, not washed out. BT.601 sources match
  the original after conversion (2.3/255); renders carry BT.709 tags.
- Detection: PQ, HLG, Log-looking, interlaced, VFR, black bars, open-GOP HEVC all found; SDR stays clean.
- Stabilize: jitter on a shaken real shot 11.8 -> 6.8. Denoise on real grain: +0.8 / +3 dB (hqdn3d),
  +4-6 dB (nlmeans, slow). Redact, reverse, smooth (2x with new frames), loop, v360, straighten measured.
- Ramp/freeze/denoise/stabilize/HDR b-roll render together at the right length; `--dry-run` plans only.
- Delivery: reels export 1080x1920 passes every row at -14.0 LUFS; HDR delivered as BT.709 for X; a 30 s
  clip fits 2 MB by two-pass; an HDR 16:9 file fails Reels on colour and aspect; repair recovers a
  damaged recording; QA adds platform rows and a safe-zone frame.
- Sync: 200 ppm injected drift found as 188 ppm, start offset within 1 ms; the replaced recorder track
  lines up at both ends (1 ms, ~20 ppm residual). Speech-aware cuts land only on sentence ends or long
  pauses. Grid, audiogram, Ken Burns, cached batch (second run all cached), HTML report.

### Phase 4 status (2026-11-04): VFX and 3D

Built:
- **3D templates** (Three.js, `mg/lib/three-kit.js`): title_3d (extruded bevelled TTF glyphs for Latin,
  shaped "slab" text for Bangla and any script), logo_3d (SVG extruded in its own fills, PNG slab, name
  fallback), product_spin, device_mockup (phone/tablet/laptop, frame-exact video screens), particles
  (dust, bokeh, snow, stars, sparks, confetti; deterministic), camera_flythrough, chart_3d, globe. Same
  HTML in the renderer and the Studio (three.js from jsDelivr through an import map).
- **Blender** (`scripts/vedit/blender.py`, `blender/*.py`): title_3d, logo_3d, product_turntable; overlay
  `mg.engine: "blender"` and CustomFX `kind: "blender"`; RGBA PNG frames -> WebM alpha / ProRes 4444 /
  green key. Bangla refused (Blender does not shape it) with a pointer to the Three.js template.
- **VFX in source space** (`scripts/vedit/vfx/`): object tracking (optical flow + VitTrack hybrid),
  multi-face tracking (YuNet), planar tracking (RANSAC homography from the reference frame, re-seeded),
  screen suggestions, tracked redaction (mask layers), screen inserts (`screen[]`), overlays that follow a
  track (`attach`, per-frame sendcmd), person matting (MODNet + fast guided filter + motion-gated temporal
  smoothing) for `subject` (background blur/swap/darken, outline, glow, `above` = text behind the person
  via a framed RGBA subject layer), depth (Depth-Anything-V2-Small): 3D photo parallax, depth of field on
  stills and clips with auto focus on the face. Camera FX: whip / zoom-blur transitions, motion blur,
  handheld drift, whip effect. `vedit vfx ...` CLI, Studio clip controls (cut-out, text behind, depth of
  field, face blur request, four-corner screen picker), routes, hand-off notes, references vfx.md and
  blender.md.

Fixed on the way (all renders benefit):
- FFmpeg 8.1 dropped main-track frames when an overlay that starts later shares a process with loudnorm
  (345 of 414 frames survived; the picture froze for seconds per graphic). Picture and sound now run as
  separate processes and are muxed.
- A `-loop 1` still image feeding an overlay could stall the compose: stills now loop inside the graph.
- Segments from differently tagged sources (untagged, BT.601, RGB-blended VFX) made FFmpeg reconfigure
  mid-stream and an xfade stopped early: every segment now leaves tagged BT.709 / TV range.
- A transition on a clip starting at source 0 (no handle) shortened the timeline: the edge frame is held.
- tmix with `enable` dropped frames: motion blur blurs a trimmed copy and overlays it.
- Segment cache keys carry a version, so filter-chain changes re-render cached clips.

Verified (`tests/test_phase4.py --blender`: 46/46; regressions test_v2 22/22, test_phase2 --render 24/24,
test_phase3 35/35, test_port 50/50):
- Tracking on synthetic footage with ground truth: object centre error 2.4 px (IoU 0.97, VitTrack alone
  7 px); planar corners 0.43 px mean, 0.61 px p95; the screen suggestion lands 12 px from the true corners.
- In renders: the insert fills 95 % of the moving screen with 0.2 % outside it; the attached label sits
  within 2-5 px of the tracked box centre; a tracked face blur drops detail 31 -> 5 and YuNet no longer
  finds the face; every render keeps 414/414 frames.
- Cut-outs: titles never draw over the person (0.00 %), background detail 0.29 of the original while the
  person keeps it, outline on 45 % of the edge; still cut-outs keep the person and remove the room
  (MODNet 2 s, BiRefNet ~1 min per still).
- Depth: the speaker reads nearer than the wall (0.71 vs 0.27); auto-focus keeps the face and softens the
  wall to 0.48 of its detail; 3D photo moves without revealing edges.
- Camera: whip keeps 13.8 s / 414 frames with detail 1421 -> 54 at the cut; motion blur softens only its
  window; handheld drift moves ~9 px per 0.4 s.
- Speed here (no NVIDIA): 3D templates ~5 frames/s at 1080x1920; MODNet matte ~3 frames/s (8 ORT threads:
  250 ms vs 409 ms default, 1115 ms with all 18); Blender EEVEE ~2 s per frame at 540p.
- Not tested: Fusion (needs Resolve Studio); Studio UI clicks of the new controls (JS syntax and
  bake/ops parity checked; driving the owner's browser needs their OK).

### Phase 5 status (2026-11-04): voices, environments, performance learning

Built:
- **Voices** (`scripts/vedit/voice/`, `vedit voice list|say|vo|clone|compare`): one interface over Kokoro
  (54 offline voices, English + 7 languages; full-precision weights optional and 3-4x faster here), offline
  Bangla (Coqui VITS female, Mimic 3 multi-speaker), Microsoft Edge online voices (best free Bangla, exact
  word times), Pocket TTS cloning from a 15 s reference, OpenVoice V2 tone conversion (the owner's voice in
  any language, e.g. Edge Bangla moved to their timbre) and ElevenLabs. Sentences are spoken one by one with
  pauses vedit places, so sentence boundaries are exact; word times come from the service, from Whisper
  aligned to the script (English) or are spread inside each sentence. Bangla numbers are spelled for the
  offline Bangla voices. Every voice carries its licence and a commercial flag; clones need the speaker's
  consent in words, stored with the voice. Tool venvs: `voice` (sherpa-onnx 1.13.8 + edge-tts) and
  `openvoice` (PyTorch CPU). Voiceovers go into an edit as the main track (faceless; the renderer now draws
  a canvas-colour picture for audio-only main clips) or as VO clips whose words join the captions (engine
  and Studio JS alike).
- **Environments** (`vedit env`, `references/environments.md`): surface detection (Claude Code on Windows,
  Claude app via local MCP, Claude app VM, macOS, lite), Claude desktop app MCP registration that merges
  into the Microsoft Store build's config under `%LOCALAPPDATA%\Claude-Data` (backup, idempotent, refuses
  while the app is open because it rewrites its config from memory), new MCP tools `read_doc`, `view_image`,
  `env`, and the official Claude-app launcher skill (`app/claude-app/video-editing/SKILL.md`, zip via
  `vedit env launcher`; routes: MCP tools, remote device tools, lite). Tool venvs are per OS
  (`.cache/tools-<os>` off Windows) and the `vedit` shell launcher keeps a VM-local engine venv when the
  folder is shared with Windows, so neither side rebuilds the other's.
- **Performance learning** (`vedit publish link`, `vedit analytics auth|pull|import|report|learn`,
  `references/analytics.md`): retention from YouTube Studio CSV exports or the YouTube Analytics API through
  the owner's own OAuth client (PKCE, loopback; they sign in), mapped onto the edit: drops and rewatches with
  what was on screen and being said, element lifts per graphic / b-roll / sound, a chart PNG; `learn` feeds
  the profile (`performance`: median hook and average retention, drop causes) and nudges routes in
  `vedit route plan` by measured lift (2+ observations, at most 2 points).

Found on the way:
- sherpa-onnx 2.0 removed its built-in espeak-ng: Kokoro silently skipped English words missing from its
  lexicon (names, brands), could not speak its other languages, and Piper/Mimic 3 voices failed. Pinned
  1.13.8 (the last release with espeak inside, already with Pocket TTS).
- Giving Whisper the script as its prompt made it skip and invent words (it treats a prompt as text already
  said); alignment uses no prompt (100 % of words matched on Kokoro English).
- The int8 Kokoro export ran 2.6-3.5x slower than real time on this CPU; the fp32 export runs at 0.87x.

Verified (`tests/test_phase5.py`: 38/38; regressions test_v2 22/22, test_phase2 --render 24/24, test_phase3
35/35, test_port 50/50, test_phase4 42/42 (Blender checks unchanged since phase 4)):
- Kokoro English re-transcribes word for word (WER 0.00) with Whisper-aligned times (100 % matched); names
  outside the lexicon are spoken; the Spanish voice speaks Spanish (WER 0.00).
- Bangla: Edge, Coqui and Mimic 3 each give two exact sentences and a time for every word; Whisper reads
  them back at character error rates of about 0.14 (Edge), 0.32 (Coqui) and 0.29 (Mimic 3); the placed pause
  between sentences is silent.
- Cloning: no consent, no clone; Pocket TTS lands on the target speaker (similarity 0.58 vs 0.12 for
  another voice); OpenVoice moves Edge Bangla towards the target (0.45 vs 0.39 for the base voice); a clone
  over an online base voice inherits the stricter licence flag.
- A faceless Bangla voiceover project renders at the voice's length (8.07 s) with audible voice (-15 LUFS)
  and captions drawn from it; the Studio's JS builds the same voiceover captions as the engine; a VO clip
  over footage adds its words at its place.
- Environments: surface and engine readiness reported; the MCP config merge keeps other settings and
  servers, backs up, is idempotent and will not replace someone else's server; the registered command
  serves 24 tools over stdio, including docs and images; the launcher zip carries this PC's path; synced
  hand-made launchers are told apart from the official one.
- Analytics: a drop planted at 40-45 % of the e2e edit is found at 12.58-14.15 s (planted 12.6-14.1 s) with
  the words being said; a planted rewatch at 22.0 s; m:ss CSVs read; the API pull works against mocked Google
  endpoints; the OAuth flow (PKCE, loopback) completes against a mocked token endpoint; learning puts
  performance into the profile and measured lifts into the route planner.
- Not tested live: the owner's YouTube account (needs their OAuth client), the Claude app with the MCP entry
  (the app must be closed to register it; the owner restarts it), the launcher in the Claude app (the owner
  uploads the zip), the Studio player with an audio-only main track, macOS.

### Phase 6 status (2026-11-05): animated pieces, beat map, measured QA, music made in code

Agreed after studying github.com/cth9191/animate (MIT, © 2026 cth9191; cloned to `C:\Workspace\Projects\Public\animate`,
vetted as source only with no network code). The owner's rules:
- take what beats vedit's own and rebuild it inside vedit; keep vedit's parts where they are already better;
- support every use: inserts, whole shorts, histories, product reels;
- also take the beat-map fix, the measured QA checks and the music made in code;
- the story and craft rules apply to animated pieces only.

Built:
- **Animated pieces** (`anim/`, `scripts/vedit/anim/`, `vedit anim ...`, `references/animation.md`). animate's
  pieces are carried over:
  - the drawing kit (seeded hand-drawn lines that boil on 2s, ink / paint / hatch / pencil / stipple / grain,
    cameras, springs);
  - the shape-morph renderer and the storyboard;
  - the 7 styles (cut paper, crosshatch, riso, sketchbook, math, pixel, isometric) with demos, the templates
    and the 60 s example;
  - the story grammar, kept for animated pieces only.

  Adapted for vedit:
  - **Bangla:** per-letter effects step by grapheme clusters (Chrome keeps ক্ষ, ষ্ট্র, স্ত্রী whole), and
    bundled OFL fonts come first in every stack (Caveat Brush, Permanent Marker, Atma, Galada, Hind Siliguri,
    Tiro Bangla). The pixel style rasterises Bangla at its low resolution.
  - **Doodles:** an overlay mode (transparent paper, no backdrop or morphs) for drawing over footage.
  - **Score:** it doesn't loop in edits (the ring-out is kept, never folded onto the start). Notes are created
    about 1 s before they sound, which made a 45 s bed render 1.5-2x faster.
  - **Text:** the typing and lettering functions set their own alignment.

  How it runs inside vedit:
  - A Python build makes a one-file page with a vedit adapter (`__seek`, `__duration`, `__ready`, format from
    `__VEDIT_DATA__`, sub-frame motion blur, fonts preloaded).
  - Pieces render through vedit's renderer (system Chrome, GPU).
  - `vedit anim voice` times a piece to any vedit voice (`VOICE`, `VL()`, `VW()`).
  - `vedit anim beats` maps the owner's track.
  - `vedit anim capture` screenshots the owner's own site.
  - `vedit anim review` checks the cut grid, morph grid, dead beats, narration pace, story arc, anchor, text
    and sound, and writes per-shot sheets and phone.jpg.
  - `vedit anim measure | shotlog | compare | gallery | save-style` make new looks from references.
  - `vedit anim add --as insert|short|overlay` places a piece: an MG overlay, rendered where the engine looks;
    the score stems or the owner's track as music and sfx clips (0 dB without speech, -12 dB and ducked under
    it); the piece's VO as a VO clip.
  - Pieces up to about 190 KB play live in the Studio; bigger ones play their rendered proxy.
    `vedit anim board --cards` gives one card per storyboard panel.
- **Beat map** (`audio.beats`, `vedit beats`): animate's method in numpy (log spectral flux, autocorrelation
  candidates with metrical relatives, ±2 % comb refinement over the whole track) plus:
  - a weighted fit to the onsets themselves;
  - a measured latency correction (34.5 ms);
  - a loudness-based double-time rule;
  - downbeats from the kick;
  - hits, the loudest moment, drops, other tempos and a confidence figure.

  `vedit beats snap` moves montage and b-roll cuts onto the grid: a dry run first, then a ripple that keeps the
  music in place and never cuts into a word. `AudioClip.sync` marks a music clip whose cuts should sit on its
  grid. The audio cache no longer shares a file between two same-named tracks.
- **Measured QA** (`qa.measured_checks`, `scripts/vedit/checks.py`, the renderer's `--probe-text`):
  - `text_cut` / `text_ui` / `text_overlap`: from the graphics' own pages (canvas text calls and DOM text),
    plus caption words too wide to wrap;
  - `static`: no visual event and no motion for over 4 s on shorts, 8 s on long-form;
  - `pace`: generated VO over 3.5 words/s (Bangla 3.0);
  - `beat_grid`;
  - `sound_arc`: the silence before a `payoff` marker and the loudest moment on it.

  `vedit capabilities` and `doctor` report whether WebGL reaches the GPU.
- **Music made in code** (`vedit score compose`, `presets/scores/*.json`, 7 moods): the edit's length, chapters
  and payoff shape a bed played by animate's synth, rendered headless (mix only: one pass). It is the owner's,
  and ranks below their tracks and good library music.
- **Renderer** (`mg/renderer/render.mjs`):
  - new passes: `--info`, `--stills`, `--board`, `--audio` / `--audio-parts`, `--probe-text`, `--hash-frames`;
  - a WebGL GPU report on every run;
  - the number of Chrome workers by default now also depends on free memory (each headless Chrome with its GPU
    process holds about 0.6-0.9 GB), after a 4-browser test render pushed the 16 GB laptop to 1.5 GB free;
  - an edited composition re-renders (its content is in the cache key).
- `mg`: `alpha: false` gives one opaque MP4, and `data.fps` sets a composition's own frame rate.
- Routes:
  - a new need, `animation` (anim_styles first, then anim_new_style, custom HTML, AI video);
  - `scene_clip.anim_scene`, `motion_graphic.anim_overlay`, `music.code_score`.
- `styles.analyze_reference` gains a per-second shot log (`rhythm`).
- The voice engine speaks explicit lines with their own pauses; a line's start is where its speech starts.

Found on the way:
- The old beat finder rounded the beat to whole analysis frames: a 120 BPM click read 117.5 BPM and the grid was a
  whole beat late by 29 s. The new one also found its own beats 34 ms early (the onset envelope lags), now
  corrected, and read a 174 BPM loop as 87: the double-time rule compares on- and off-beat energy in linear flux,
  because the log flux doubled an 87 BPM loop.
- A voiced line's start sat 43-51 ms before its speech (the silence kept around each trimmed line); it now starts
  on the speech (3-11 ms).
- Sketchbook drew Bangla letters out of order: a caller's centred `textAlign` shifted every glyph. The lettering
  functions set their own alignment, and the Bangla test checks the glyph order.
- The live-piece limit (240 KB) was above the Studio's document limit (200 KB); it is now 190 KB.

Verified so far (`tests/test_phase6.py`, run one part at a time: 17/17):
- Beats (5/5): click tracks at 87, 100, 120, 128, 140 and 174 BPM, 60 s each, read exactly, and the grid stays
  within 1.1 ms of the clicks to the end; drum loops over a pad (87-140 BPM) within 1.4 ms; every bar starts on
  the kick; a planted drop (20.0-21.4 s) and the hit after it (21.5 s) are found; a real music clip reads
  100.0 BPM at confidence 0.92.
- Snap (1/1): three off-beat montage cuts land on the beat after `--apply` (0/3 before; a dry run first).
- Formats (2/2): one piece renders 1080x1920 and 1920x1080, laid out for each; the piece draws its own
  storyboard, one panel image and one Studio card per beat.
- Voice (4/4): Kokoro English lines start 3-7 ms from their speech and the piece is as long as the voice; a
  re-take moves a later line by 1.89 s and the scenes cued on it; `VW` / `VL` land on the spoken words; Edge
  Bangla lines start within 5-11 ms, with every word timed.
- Bangla (2/2): all 7 styles draw a Bangla caption and typing line whole (conjuncts as one cluster, the letters
  in order), nothing cut off, no page errors.
- Wiring (3/3): the route planner ranks the shipped styles first for animation; the SKILL.md description is 1022
  characters; animate's MIT notice ships and is credited.
- Measured by hand during the build: the cut-paper demo is an 88 KB page and renders frame-identical twice, with
  WebGL on the GPU (ANGLE, Intel Arc, D3D11); a 6 s demo (144 frames) renders in about 12 s when memory is free;
  the warm score puts its loudest moment on the payoff (30.0 s) after 1.1 s of silence, at -14.75 LUFS (upbeat:
  0.9 s, -15.6 LUFS).

Left for later (they need about 4 GB of free memory; the laptop had 0.9-1.3 GB with the owner's other work open,
and a run under that pressure was stopped by Windows):
- `styles`: all 7 demos rendered twice (identical frames), the score stems summing to the mix, the GPU report.
  Cut paper, crosshatch and riso rendered before the starved run timed out; sketchbook, math, pixel and isometric
  did not.
- `example` (the 60 s history of AI), `edit` (an insert in the e2e edit, the Studio bundle, doodles over footage,
  a faceless short), `qa` (planted problems flagged, a clean edit clean), `score` (the 45 s bed in a render).
- Regressions: test_v2, test_phase2 `--render`, test_phase3, test_port, test_phase4, test_phase5.
- Run: `PYTHONUTF8=1 scripts/.venv/Scripts/python.exe tests/test_phase6.py <part>`, one part at a time
  (`P6_STYLES=a,b` picks styles).

Not tested live: a piece playing in the published Studio, `anim capture` on a real site, ElevenLabs lines in
`anim voice`, macOS.

Review and release checks (2026-11-05, with the render tests still waiting for memory):
- A read-through of the shared code Phase 6 touched (QA, MG cache keys, renderer passes, voice lines,
  Studio pieces, beat snap, piece builds) fixed:
  - text probes cached two folders up from the render (stray `mg/` folders for a `vedit qa --render`
    file outside the project);
  - caption widths measured 1.2-1.9x too wide: libass sizes a font by its OS/2 Windows cell height, not
    its em. Against libass renders the check is now within 0-2 % (Bangla 15 % wide, on the safe side), and
    finds Luckiest Guy, Anton and Atma, which it skipped before;
  - the still-stretch measure made one int16 copy of every frame (about 1 GB for an hour of 16:9 at
    8 fps), now chunked;
  - hand-written caption chunks didn't move with a snap ripple;
  - a narration line containing `</script>` could end a piece's script.
- One known side effect: MG overlays rendered before phase 6 re-render once, because the cache key now
  carries the composition's own frame rate and file content.
- A fresh clone of `v2` (4 MB) set up in 46 s from the local caches (uv, npm; fonts copied in) and doctor
  said READY. In the clone, every style demo, both templates and the 60 s example built, and the beat map
  read a 120 BPM click as 120.0 BPM with 10 bars.

After the release (2026-11-07):
- `.gitignore` also covers `.env` files, Remotion's lockfile (made on first use), Claude Code's local settings
  and macOS `._*` files.
- Setup, updates and the launchers install from the shipped lockfiles without rewriting them: `npm ci` for the
  renderer, `uv sync --frozen`, and `uv run --frozen` in `vedit`, `vedit.cmd` and the Claude-app entry. Before
  this, an npm or uv of another version could rewrite `mg/renderer/package-lock.json` or `scripts/uv.lock`,
  and the changed tracked file blocked `vedit update`. Now an update puts back a lockfile that something else
  rewrote (an older vedit, npm or uv by hand), and any other local edit still stops it.
- `vedit update`'s npm step and Remotion's first-use install called plain `npm`, which Windows can't start
  without its `.cmd`; fixed.

## 9. v2.1 (agreed 2026-11-11, built phase by phase on `main`)

**Why.** The owner shared five short videos about Claude video skills and asked for everything new or better
that vedit can take from them. Every repo was read through `gh api`. The useful ones are cloned to
`C:\Workspace\Projects\Public`, checked for executables and hooks and read as text; nothing from a clone runs.

**Owner decisions:**
- **Scope:** P7–P11, then P12 (our renderer runs HyperFrames items).
- **HyperFrames:** an add-on through its pinned CLI, with telemetry off.
- **Downloads**, each asked with its size first: instrument packs, OmniVoice, a separation model, the
  HyperFrames CLI.
- **Dubbing:** an optional add-on (free voices, optional VoiceStudio bridge).
- **Character:** an original one; 3 concepts, the owner picks; never Clawd. Picked 2026-11-11: **Moni** (মণি),
  an ink drop wearing a fountain-pen nib (the others were Bijli, a lightning spark, and Ghuri, a paper kite).
- **Effects:** all ~45 named effects plus 9 cards.
- **Footage:** selfie, sit-down, screen and faceless.
- **Screen:** a recorder with auto-zoom.
- **Style cards:** the 66 lemo-opuscar cards shipped with previews, credited LemoLab.
- **Workflow:** commits straight onto `main`, pushed only on the owner's word; a report after each phase.

| Repo | Licence | Taken |
|---|---|---|
| heygen-com/hyperframes | Apache-2.0 | registry (≈450 items) as an add-on; motion, overlay and review numbers |
| hopkinsmv/reel-kit (Justyn Berkovits) | MIT | grammar numbers, J-cut method, style onboarding; 17 effects + 9 cards (P9) |
| lemomo-ai/lemo-opuscar | MIT code, CC BY 4.0 stills | true-peak loop; style catalog, sampler, ASR and reading checks (P8-P11) |
| JohnHeibel/ClaudeAnimationBase, tuzhechen2005/opus-video-skills | MIT | character-rig techniques; kinetic-reel template (P11) |
| pyang5166/gbro-collage-broll, howseen-ai/claude-motion-design | MIT | collage gates and metaphor brief; music-drop fit, remake (P10-P11) |
| nateherkai/herk-edit-kit, WhiteTowerAI/cut-as-code | MIT | caption and cut QA rules (P8) |
| kajisho5/ffmpeg-skill | MIT | 33 commits (v3.0–3.2.3) into the port (P7) |
| feitangyuan/onetake | PolyForm Noncommercial | ideas only (continuity score, carried transitions), built our own way |
| debpalash/VoiceStudio, k2-fsa/OmniVoice | AGPL-3.0 / weights CC-BY-NC | interop only (localhost API), flagged non-commercial |

### Phase 7 status (2026-11-11): port update, split edits, edit grammars, screen recordings

- **ffmpeg-skill v3.x:**
  - Each clip's sound and the transcription audio stay on the file clock (`aresample=async=1:first_pts=0`), so a
    sound track that starts after the picture is no longer pulled early.
  - Alpha masters (`prores4444`, `prores4444xq`, `qtrle`, `vp9-alpha`) refuse opaque sources and read the alpha
    back. `key-fill` writes fill + key; `dnxhr-*` editing masters.
  - `youtube-hdr` carries HDR10 static metadata and checks it.
  - Broadcast legal levels (`--levels`) and `--legalize`.
  - Loudness versions (`delivery loudness --versions`).
  - The true peak is re-checked after AAC with up to 3 lower-ceiling passes.
  - Broadcast safe guides (`--guides`).
  - Seamless loops (`fix loop --crossfade`) with the seam measured on the written file over a ±3-frame window,
    because a stream-copied repeat holds a duplicate frame at the join.
  - Smart cut falls back to an accurate cut when its frame count is off.
- **J/L split edits:**
  - `Clip.audio_lead`; `Edit.split_leads()` clamps each lead to the source handle and to whole frames.
  - Pictures are cut at the shifted joins over the sound at the keeps (render), so captions and length never
    move.
  - Every output carries it: the Studio player, FCPXML/XML/OTIO/EDL/MLT (picture-only clips plus a detached
    dialogue track) and CapCut (a dialogue audio track).
  - Verified frame-exact on a bar-coded test clip: J holds the old picture 9 frames, L brings the new one 9 frames
    early, with the right tone underneath.
- **`Zoom.duration`:** a move that then holds, used by the settle. Carried by render, b-roll, exports, the Studio
  and CapCut.
- **Edit grammars** (`vedit grammar`):
  - produced / selfie / showcase / tutorial / faceless, at calm / normal / punchy pace;
  - J leads stopped before cuts already in the take; WIDE/CLOSE framings anchored on the face; settles; the
    turn's punch-in; black-and-white limits; hard zooms; showcase transitions; caption layout;
  - QA's static limit and pace cards.
  A brand kit's `default_grammar`, `pace` and `modes` override them; `vedit brand board` writes the style board.
- **Screen recordings** (`vedit record`):
  - ddagrab or gdigrab with the cursor hidden; a 120 Hz pointer/button log (shortcuts only with `--keys`, never
    typed text); Ctrl+Shift+F10 stops.
  - Auto-zoom windows from click clusters or from on-screen changes.
  - The `cursor_path` graphic redraws the smoothed pointer through the zooms.
  - The tutorial grammar runs both.
- **Tests:** `tests/test_phase7.py` 35/35 light, plus 8 tiny renders (`--render`); test_phase3 hand-off
  regression 35/35. The E2E-size render regressions wait for 4 GB of free RAM.

### Phase 8 status (2026-11-11): QA and review

- **New checks** in `checks.py` and `qa.py`, each tested against a planted fault and a clean case:
  - `caption_contrast` (WCAG ratio of the picture behind each caption against its colour; a box or thick outline
    relaxes it);
  - `caption_over_mouth` (YuNet mouth landmarks; a warning in the first 2.5 s);
  - `text_floor` (2.6 % of the short side) and `read_time` (0.5 s + 0.3 s a word, 0.35 for Bangla, typewriters
    counted from the first letter);
  - `clipped_word` (a clip edge inside a word, confirmed by speech energy past the edge, because Whisper
    stretches sentence-final words into the breath);
  - `flash` (1–2 frame shots), `first_frame` and `cadence`;
  - `--deep`: `lipsync` (cross-correlated per clip) and `cut_words` (re-transcribes ±1.2 s around each cut,
    base.en for English).
- **Fixes:**
  - The cut sheets now show −0.2 s, the last frame, the first frame and +0.2 s per cut; plus a 360 px phone
    sheet.
  - The static check no longer counts a held zoom as motion.
  - Captions now break at picture cuts and end on the cut frame.
- **The E2E edit had two clipped final consonants** ("it.", "smart."). `clipped_word` found them; they were real
  (speech energy past the edge).
- **`vedit mg lint`:**
  - a static scan plus the renderer's `--lint` pass: clock, random, timers, rAF, fetch while seeking; network;
    endless repeats; layout tweens; GSAP tweens outside registered timelines, caught when GSAP loads;
  - `--assert` checks `.motion.json` assertions.
  - Three shipped templates moved to transforms: `subscribe_cta`, `logo_sting` (tracking-in as per-letter
    transforms, Bangla words whole) and `shape_wipe`. Stills match within 0.33/255.
  - All 27 templates are now clean.
- **Animated-piece review:** `carry` (continuity at boundaries; a `continuous` piece must carry) and `strobe`
  (fast sharp moves without sub-frame blur).
- **The review protocol** in `references/director.md`: P0/P1/P2 notes, the banned-defaults list,
  adjectives-to-numbers, persona panel, `qa/REVIEW.md`.
- **Tests:** `tests/test_phase8.py`, 27/27 light and 29/29 with `--deep`. A full QA on the E2E render took 85 s
  with no check errors.

### Phase 9 status (2026-11-11): the effects library and the HyperFrames add-on

- **`vedit effects list|show|add|preview`** (`effects.py`): 40 talking-head effects (`fx_*`), 9 data cards
  (`card_*`) and 7 footage effects, all in `mg/templates/index.json` with `group`, `layer` (over, behind, full),
  `needs` and data keys.
  - **What `add` makes from the footage** (`<p>/assets/fx/`):
    - `frame` and `cutout` (MODNet);
    - `mask` (the light parts, for the light/dark type split);
    - `plate` (the speaker inpainted out, at quarter size);
    - `face` (YuNet, clamped to the frame);
    - `timeline` (fx_nle_timeline drawn from edit.json).
  - **Timing:** `still` (where in the effect the stills come from; freeze effects take them at 0) and `anchor`
    (an effect starts early so its moment lands on `--at`).
  - **Layering:**
    - behind effects go on layer -1 and set `subject.above: 0` on every main clip under them;
    - `--layer` overrides an effect's own layer (the kinetic hook in front of the speaker or behind them);
    - the orbit ring is placed as two overlays (back half behind, front half on top).
  - **Footage effects** change edit.json:
    - grade slider, mood curtain and eyedropper: split, wipe, the new look, an optional `--until` split;
    - film look and impact frame: new `film` and `impact` EffectItem renders;
    - rack focus: a depth pull;
    - dolly zoom: the zoom plus `subject.hold_zoom`.
- **`Overlay.inside`** (a clip id): the overlay shows only inside that clip's person, cut by the live matte in
  compose (the overlay's alpha times the person layer's alpha). `mg.render_overlay` draws our renderer's WebM
  whole (`live_matte`) and keeps the still cut-out in the CapCut copies; the cache key of every other overlay is
  unchanged. Tested with a stand-in person layer (green inside, the clip outside).
- **`mg/lib/fxkit.js`** (`window.F`), the shared kit:
  - assets through `/__abs/`, `F.ready` for images and fonts;
  - timeline-driven text: type, count, stamp;
  - closed-form spring and fall;
  - the light/dark split;
  - the 1080x1920 card space fitted on wider frames;
  - `F.readable` (3:1 contrast);
  - generic UI chrome.

  The Studio publishes it.
- **Effects:**
  - 16 adapted from reel-kit (MIT, credited in each file).
  - The editor's other named effects, rebuilt (title card already shipped).
  - The 9 cards, on reel-kit's card geometry. The scissors chart code is adapted; the dollar card draws a made-up
    note instead of the bill scan.
  - Camera transitions stay with the existing Transitions and the showcase grammar.
- **Review:**
  - Every effect and card was linted in the renderer and looked at in stills at 540x960; the cards also at 960x540.
  - Fixes from looking:
    - word stamp, kinetic hook and magazine masthead fill their width (V.fit on inline boxes, after fonts load);
    - the plane grid became a night stage behind the speaker;
    - the banknote portrait centres on the face;
    - the head stack lines up sideways when there is no headroom;
    - page scroll draws a stand-in page without a capture;
    - the file-drop stamps stack;
    - card text meets the 28 px floor;
    - the source card's tags land on the line ends.
- **Lint:**
  - Blade slice and file drop rendered blank: a top-level `const top` is a SyntaxError in Chrome (`window.top`).
  - The old lint passed both. It now has a static rule for top-level top/location/document/window, and the
    runtime pass reports page exceptions (`[page exception]` from render.mjs) and missing files.
- **Previews:** `vedit effects previews` renders the shipped stills (`mg/templates/previews/`, 49 files, 532 KB)
  over a drawn stand-in shot (no real person in the repo). `effects show` points at them. The Studio library has
  new Effects, Data cards and Footage effects sections with the stills; each sends Claude an `effect` request at
  the playhead. Footage stills don't show in the Studio until the overlay is rendered.
- **`vedit hf status|install|catalog|add|render`** (`hf.py`, add-on `hyperframes`):
  - `presets/hf_catalog.json` indexes the registry: 210 blocks, 238 components, 8 examples. 27 brand look-alikes
    are flagged and left out of search unless asked.
  - `add` builds `<p>/custom/hf/<item>_<hash>/` (init --skip-skills, add --vars, a mount on the canvas, check),
    renders a transparent WebM (or an MP4) and places it as an overlay. Components are installed for Claude to
    wire up, then `hf render`.
  - The CLI is pinned at `hyperframes@0.9.30`, 117 MB on disk with its dependencies, npm `--ignore-scripts`. Every call runs with
    telemetry, update checks and skills off and uses the system Chrome. vedit never runs `events`, `feedback`,
    `publish` or the cloud commands.
  - Installed on 2026-11-11 after the owner's OK (117 MB on disk). The only binaries are esbuild and sharp, both
    npm prebuilts. A missing CLI answers `needs_download`.
  - **Verified** with `tests/netlog.cjs` logging every connection of the CLI's Node processes:
    - `add` fetches the item from raw.githubusercontent.com;
    - `check` and `render` load fonts and GSAP from Google Fonts and jsDelivr;
    - zero connections to PostHog (the telemetry endpoint). The code returns early on
      `HYPERFRAMES_NO_TELEMETRY=1`.
  - **Further switches vedit sets:**
    - `HYPERFRAMES_NO_AUTO_INSTALL` and `HYPERFRAMES_NO_OPTIONAL_INSTALL`: no installs behind the owner's back;
    - `HYPERFRAMES_NO_PREVIEW_DISCOVERY`: no local port scan (210 logged connections fell to 6);
    - `CI=1` on `check`: no warm-check daemon, which otherwise keeps a headless Chrome running for 5 minutes.
  - `lt-neon-border` rendered with alpha (ALPHA_MODE=1) with the owner's name and role, and composited in
    vedit's render. Undeclared variables are now reported: `lt-clean-bar` has no variables, its text is in its
    HTML.
- **Routes:** `effects_library` (motion graphics, ranked first), `hf_registry`, `footage_effects` (vfx).
- **Tests:** `tests/test_phase9.py`, 38/38 light (including FFmpeg-only renders of the live matte and of the film and impact effects; the film gate weave now moves only inside its window). Regressions: phase 7 35/35, phase 8 27/27. `--render` (the
  stills at both ratios and a render with footage effects, a behind effect and the live matte) needs 4 GB free.
- **Open:**
  - The `--render` run (the stills and the footage-effect render) waits for 4 GB of free memory. Its HyperFrames
    checks pass (4/4).
  - Playing the HyperFrames proxy in the Studio is covered by the Studio browser test, which is still open.

### Phase 10 status (2026-11-11): music, sound and voice

- **Downloads the owner agreed to, all checked:**
  - the five lemo-opuscar instrument packs, 1,421.5 MB, sha256 from its release manifest, unpacked without the
    `core/audio/` prefix into `.cache/models/instruments/`;
  - Spleeter 2-stem fp16, 35.3 MB. The release's `checksum.txt` predates the file's re-upload, so the hash is
    pinned from two matching downloads.
  - OmniVoice waits: the owner chose "later, when needed".
- **The sampler** (`sampler.py`): lemo-opuscar's sampler ported (97 instruments).
  - Decoding and transposing go through FFmpeg's soxr; the filters, the limiter and the reverb are numpy FFT. The
    core still needs no soundfile, soxr or scipy.
  - Long notes are extended by aligned grains: a 10 s erhu from a 2.6 s sample, with no clicks.
  - `credits()` gives the CC BY lines.
  - `pluck.py` (guqin, pipa, shamisen, koto, banjo) is not ported: it needs numba, a JIT compiler install, and the
    libraries already cover harp, guitars, ukulele, a guzheng-like zither, kalimba and mbira.
- **Scores on real instruments:**
  - `arrange()` records the events beside the synth lines. The synth output is byte-identical for all 7 moods.
  - `render_real()` plays them. Each mood names its orchestra in `real`.
  - Making the payoff the loudest moment took three steps:
    - the bed's peaks are limited at -4.4 dBFS;
    - the payoff layer (hit, chord, chime) goes 4 dB over the bed's loudest moment;
    - anything within 3.5 dB of it is turned down.

    A 2 dB margin was not enough: phase 6's QA found the render's loudness stage squeezed the short hit.
  - All 7 moods pass the payoff check at 30 s and 45 s (silence of about 1.1 s, the loudest moment on the payoff,
    RMS about -17 dBFS), in 7-30 s each.
  - `--engine auto|real|synth`; `vedit score instruments`.
- **`vedit music drops|fit`:**
  - Drops are where the low band and the whole mix rise over the next 4 s, snapped to a downbeat. On a planted
    track the drop is found at 8.001 s (truth 8.0).
  - `fit` lands the drop on the payoff marker within 0.06 s.
- **Sound effects:** reel-kit's code-made set rebuilt on numpy: stamp, key, typing, clicks_run, scratch, switch_off,
  drum_hit, boom_low, riser_long, whoosh_deep. The synth kit has roles for them.
- **`vedit voice check` and `vo --check`:**
  - numbers are compared by value: digits, words, years in pairs, decimals, Bangla digits;
  - names (capitalised words in a sentence) must be heard; English is compared word by word, Bangla by
    character similarity;
  - `--asr` teaches a name's Whisper spelling, and `vo --check` retakes once with hints.
  - Whisper gets decoded samples: given a path, faster-whisper's PyAV call fails with the installed PyAV.
  - It catches a planted 74-for-47 and a skipped name. A correct take passes once "Rafiq=graphic" is taught.
- **`vedit separate`:** Spleeter in the voice venv, in 30 s crossfaded pieces. On a voice over a score, the
  background comes back with 0.975 correlation and the voice stem is -87 dBFS where nobody speaks; 20 s took 3.6 s.
- **VoiceStudio:**
  - its voices appear as `voicestudio:<engine>/<voice>` when it runs (localhost:3900, or `VEDIT_VOICESTUDIO_URL`)
    and speak through its OpenAI-style API;
  - OmniVoice voices are flagged non-commercial;
  - tested against a stand-in local server. Add-on rows `voicestudio` and `dub`.
- **`vedit dub plan|make|status`:**
  - sentences with slots and length budgets; Claude writes the lines;
  - each line is voiced and fitted: the voice's speed first, then at most 1.15x tempo, then reported to re-phrase;
  - takes are kept per line text, so a re-make re-voices only the changed lines. The VITS voice varies run to run,
    so a line that fit could come out longer;
  - it writes `edit_dub_<lang>.json`: original speech muted, the dub as voiceover, the background from Spleeter,
    captions in the new language.
  - Tested: a 3-line EN to BN dub over music. Two lines were reported, shortened and fit; the preview render keeps
    the music at -15 dBFS after the last line.
- **Refactor:** `captions.timeline_words()` (dubbing reuses it). Phase 7 35/35 and phase 8 27/27 unchanged.
- **Routes:** `real_score`, `music_fit`, `voicestudio`, `dub`; `vedit_synth` and `offline_tts` how-to updated.
- **Tests:** `tests/test_phase10.py` 26/26. Phase 6's score part passes 3/3 on the real engine (-13.7 LUFS after
  the mix). Phase 9 is 37/37: its missing-CLI check now skips, because the CLI is installed.
- **For the owner:** `tests/out/listen_p10/` has a 30 s real-instrument score per mood (m4a). Claude can't hear
  them; delete the folder after listening.

### Phase 11 status, part 1 (2026-11-11): catalog, footage looks, collage, reel, transitions, remake

- **Style catalog** (`anim/catalog/`): lemo-opuscar's 66 style cards in 11 groups.
  - Each look has its STYLE.md (MIT, with a vedit preface), style.json, and a preview of about 26 KB (CC BY 4.0,
    resized; CREDITS.md).
  - `vedit anim catalog [--category|--query] | show | adopt <slug> [--as-name]`. Adopting starts
    `personal/anim/styles/<name>/` (card, reference, TODO) for the new-style procedure. `build` refreshes it from a
    checkout.
- **Footage looks:** eight aesthetics presets `look_*` after the Edit & Documentary cards.
  - Four new grades in `render.GRADES` and the Studio: `newsreel` (black and white, luma-only grain, flicker,
    vignette), `kino`, `broadcast`, `investigation`.
  - Five templates: `look_intertitle`, `look_ticker`, `look_evidence`, `look_telestrator`, `look_kino_type`. All
    were looked at; fixes: the intertitle's flicker no longer shows the footage through it, and the kino blocks are
    spaced.
  - `vedit style apply <name> --project <p>` sets the grade and the caption style and returns the rest as direction.
- **Collage B-roll** (`collage.py`, template `collage_assembly`): `brief | approve | still | animate`.
  - The gates refuse until approved (metaphor, still).
  - Photos are cut out (alpha PNGs as they are, otherwise the person or object matte), then halftoned with a cream
    keyline; paper cards are drawn; the layout keeps cards off the hero. Then ground, grain and shadows.
  - The assembly springs the pieces in from their sides in the brief's order.
- **Kinetic reels** (`reel.py`, `anim/templates/kinetic-reel/`): the opus-video-skills template adapted.
  - three.js comes through an import map: three 0.177 needs `three.core.js` beside `three.module.js`.
  - The fonts are the bundled ones, `__seek` and `__ready` come from the module, and the scrubber only exists on its
    own page.
  - `vedit reel new | score`. All six test stills render, with WebGL on the Intel Arc, and the lint is clean.
- **Transitions with a cause** (HyperFrames' measured table):
  - `dip`: a custom xfade, the outgoing shot at 60% for 3 frames;
  - `iris@x,y`: a custom xfade, a circle from a point;
  - `blur_swap` and `zoom_through`: an xfade with a blur ramp.

  Verified on colour clips: the dip measures 157 for 255, and the iris shows the next shot near its point and the
  last one far from it. The table and the graphics-level transitions are in references/editing-craft.md. The Studio
  previews them as crossfades.
- **Remake** (`remake.py`): `plan` (shots, lengths, motion, loudness, the loudest moment, a numbered sheet, the rules)
  and `compare` (the reference above, ours below, at matched moments). A 3-shot test reference was found exactly.
- **Routes:** `collage`, `catalog_style`, `kinetic_reel`, `remake`. Docs: animation.md, editing-craft.md,
  motion-graphics.md, SKILL.md. ATTRIBUTIONS: lemo styles, opus-video-skills, gbro, HyperFrames transitions.
- **Tests:** `tests/test_phase11.py`, 17/17 light and 20/20 with `--render`. Regressions: phase 7 35/35, phase 9 37/37.
- **Next:** the original character. Three concepts go to the owner as model sheets; after the pick come the rig,
  views, emotions, visemes and cycles.

### Phase 11 status, part 2 (2026-11-11): Moni, vedit's own character

- **Concepts:** three original characters drawn in code as model sheets (turnaround with construction lines, four
  expressions, three poses, a 96 px and 48 px silhouette test) and shown to the owner on a private review page:
  Bijli (a lightning spark), Ghuri (a paper kite), Moni (an ink drop in a pen-nib hat). The owner picked Moni. The
  concept rigs and sheet page stay in `anim/character/concepts/` as the design record.
- **The rig** (`anim/character/moni/rig.js`, plain JS on a 2D canvas, no clock, seeded):
  - views: front, three-quarter and side both ways, back, and a `turn` between them;
  - 24 emotions as numbers that blend (eyes, lids, brows, mouth, blush, squash, lean, energy), with extras (sparkles,
    hearts, `!` `?`, sweat, tears, steam, zzz, a shake, an ink drip for sadness);
  - 9 mouth shapes from the words' spelling, Latin and Bangla (vowel signs, consonant groups, the inherent vowel,
    the hasanta), scaled by the voice's loudness so the mouth shuts in pauses;
  - 15 acts that ease in and out (wave, point, nod, shake, shrug, cheer, hop, think, write with an ink trail, bow,
    present, hold, lookat, turn), mirrored when Moni stands on the right so it gestures into the frame; an act's own
    mood shows only over a mild emotion;
  - idle: breathing, sway, seeded blinks and glances, a talking bob;
  - a flat look and a painted one (brush texture, an outline that boils on twos); a keyline for dark footage;
  - Bangla-safe speech bubbles (wrap at spaces only, Hind Siliguri, taller lines, no letter spacing) that highlight
    the spoken word.
- **`vedit character`** (`scripts/vedit/anim/character.py`):
  - `sheet`, `emotions`, `acts`;
  - `still` (stickers and end cards, transparent, with a bubble);
  - `perform` places Moni over an edit as an MG overlay acting the voice-over. It defaults to the first vo clip and
    lines up with it; it also takes a piece's voice.json or any transcript. It adds the loudness envelope at 30 fps
    and cues (a JSON list, script-line keys, or a light default from the lines) and copies the stage into the project;
  - `check`: a lip-sync sheet at word onsets and pauses.

  Placement follows the frame: vertical stands clear of the platform buttons and above the captions; wide uses the
  bottom corner. `perform` warns when Moni crosses the captions or the UI. Pieces cast Moni with
  `character/moni/rig.js` in their build list and `MONI.at(t, MONI.fromVoice(VOICE, {...}))`.
- **End to end:** a 9.6 s line (Kokoro, 26 words, aligned with Whisper at 0.96) performed on a vertical edit. The
  lip-sync sheet showed open mouths on the vowels, pressed lips on "me", shut mouths in the pauses, a blink and the
  greeting wave. **The video render of that overlay is deferred**: free memory stayed at 2.9 to 3.6 GB, under the
  4 GB floor for render-heavy work.
- **Fixed on the way:**
  - a bare `%` in a `toolkit.py` help string made Python 3.14's argparse refuse to build the CLI;
  - the bubble was placed by the wrong head height;
  - a wave turned a joyful sticker merely happy.
- **Docs and records:**
  - references/character.md (new), SKILL.md row, animation.md pointer;
  - routes `character_moni` and `character_sticker`;
  - ATTRIBUTIONS (ClaudeAnimationBase: ideas only);
  - `anim/character/README.md`, `moni/sheet.jpg`, `concepts/lineup.jpg`.
- **Tests:** `tests/test_phase11.py`, 26/26 light and 33/33 with `--render`:
  - rig, mouth shapes, timing and purity, transcript shapes, default acting, the loudness envelope;
  - perform on an edit, an unknown emotion refused, a piece built with Moni;
  - with `--render`: the sheet, a transparent Bangla sticker, the mouth open on a word and shut in a pause (teeth and
    tongue pixels 166 against 0), the lip-sync sheet, and the stage's runtime lint.

  Regressions, light: phase 7 35/35, phase 8 27/27, phase 9 37/37, phase 10 26/26. Phase 6 (render-heavy) is
  deferred for memory.
- **Next:** P12, our renderer runs HyperFrames items.

### Phase 12 status (2026-11-11): vedit's own renderer runs HyperFrames blocks

- **The shim** (`mg/lib/hf-runtime.js`, 16 KB): it implements HyperFrames' documented composition format, written
  from its docs (format.md, runtimes.md; Apache-2.0) with no HyperFrames code copied.
  - Mounts: a fetched `data-composition-src`, or an inline JSON source. A scene `<template>` or a whole document.
  - Variables:
    - `data-composition-variables` defaults and `data-variable-values` per mount;
    - `window.__hyperframes.getVariables()` and `__hfVariables`;
    - `data-var-text` / `data-var-src` and `var(--id)`.
  - Slots: a host's `<template data-slot>`.
  - Clip windows `[start, start + duration)`, with `"id + n"` starts and the 3 s image default.
  - Media seeking.
  - Each composition's timeline on its own clock: kept out of the renderer's global seek through a hidden registry,
    `__hfTimelines`. CSS animations run on their element's clock.
  - `hf-seek` with `waitUntil`, `__hf.buildReady`, `fitTextFontSize`.
  - CDN GSAP and three are mapped to the renderer's vendor copies; any other web script is refused in the renderer.
- **The renderer:** it leaves animation clocks to a page that owns them (`__hfOwnsAnimations`), and its lint also reads
  the shim's timelines.
- **`vedit hf add --engine auto|html|cli`:**
  - `auto` follows `presets/hf_compat.json`, made by `vedit hf compat <registry>` from a scan of all 210 blocks:
    - **180 html** (38 of them load their own shipped scripts, the shader blocks, and are flagged `studio: false`);
    - **30 cli**, each with its reasons: three's r147 global build, d3 and topojson, three's examples loaded as web
      modules, a Lottie player, and others.
  - `html` writes one self-contained page, `vedit.html`:
    - the block inlined as JSON, so the Studio plays it live from the database;
    - a block made for another size scaled to fit and centred;
    - `@font-face` rules for HyperFrames' own font cache (files named by the SHA-1 of their URL), so the render
      matches offline;
    - the web-font sheets for the Studio.

    It is placed as an MG overlay (`engine: html`); the CLI only fetches the block.
  - `vedit hf verify` compares the two engines by SSIM.
- **Studio:** it ships the shim, and a block whose scripts live in the project plays from its render.

  Moni's project stage is now one self-contained page too (the rig inlined, font faces only where the renderer
  serves them), so it plays live in the Studio.
- **Verified:**
  - `tests/test_phase12.py`: 11/11 light and 16/16 with `--render`. A synthetic composition through the shim checks,
    by pixel:
    - the mount window;
    - the scene's own clock;
    - a clip window;
    - variables (mount value, default, CSS var);
    - slots.
  - A real block (camera-dolly-zoom, from the registry clone) renders and animates in vedit's renderer.
  - Regressions: phase 9 37/37, phase 11 26/26.
- **Not run yet**, deferred under the 4 GB memory floor:
  - `--cli`: five blocks (ai-answer-rank, bar-chart-race, code-highlight, camera-dolly-zoom, chromatic-radial-split)
    rendered both ways and compared by SSIM ≥ 0.95. Free memory stayed at 1.8 to 2.1 GB;
  - the Studio playing a block live in a browser.

