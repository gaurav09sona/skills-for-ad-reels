---
name: product-demo-video-director
description: Interactive director workflow for product demo videos, CLI demos, research demos, and agent workflow videos. Use when the user wants to plan, edit, polish, or generate a demo video and needs style choices before production. Starts with a structured creative intake before any recording, editing, rendering, TTS, music, avatar, or external API call.
metadata:
  tags: video, product-demo, cli-demo, research-demo, storyboard, ffmpeg, remotion, manim, playwright, captions, voiceover
---

# Product Demo Video Director

Operate as a video director for product demos, CLI demos, research demos, and agent workflow videos. This skill is not a single rendering tool. It is the intake, style, storyboard, production, and verification workflow that decides which tools to use.

Default visual reference for paper-clean-style research/product demos:

`examples/style-reference/`

Default aesthetic interpretation:

- paper-grade clarity
- white or light backgrounds when possible
- restrained typography and thin lines
- high information density with clear hierarchy
- evidence-first captions, labels, and file paths
- no decorative motion unless it explains state change
- no default background music
- no default full-time avatar or talking head
- every exported video should be reproducible from project files

## When To Use

Use this skill when the user asks to:

- make a product demo video
- edit a CLI or terminal workflow recording
- create a research or paper supplement video
- show an agent workflow, multi-agent run, or model orchestration process
- turn screen recordings into a polished demo
- create a launch video, README video, walkthrough, or social clip
- decide video style before editing
- build a reusable video-making workflow or GitHub-ready skill

## Activation Rule

Do not start recording, editing, rendering, adding subtitles, adding voiceover, adding music, creating a digital human, calling a video API, or generating final files before the intake is complete.

Only skip the full intake if the user explicitly says something like:

- `use defaults and proceed`
- `do not ask questions`
- `continue from the existing brief`

Even then, confirm the minimum defaults before destructive or expensive work:

- `target_platform` (目标平台)
- `audience` (目标受众)
- `duration` (视频时长)
- `style_preset` (风格预设)
- `source_materials` (素材来源)
- `voiceover` (旁白)
- `captions` (字幕)
- `music` (配乐)
- `avatar` (数字人)
- `external_api_allowed` (是否允许外部 API)
- `deliverables` (交付物)
- `validation_criteria` (验收标准)

## Non-Negotiable Rules

- Never default to background music. Ask first. For dense CLI/research videos, default is no music.
- Never default to a full-time digital human. Ask first. Default is none, or intro/outro only if explicitly requested.
- Never cover dense CLI output, tables, code, charts, or progress rows with persistent subtitles.
- Never overwrite previous exports. Create versioned outputs like `v1`, `v2`, `v3`.
- Never treat generated video as complete without a validation pass.
- Never leak secrets in screenshots, videos, captions, logs, filenames, or README text.
- Never use external paid/cloud APIs unless the user explicitly allows them for this run.
- Never write API keys into scripts, project files, markdown, or command logs. Use environment variables.
- Never prioritize cinematic decoration over readability for CLI/research/product demos.
- Always produce an edit decision list or storyboard before final rendering.

## Intake Workflow

Start with a compact explanation:

> I will first run a video production intake: platform, audience, duration, style, material, voiceover, captions, avatar, music, API permissions, versions, and validation. After that I will draft the storyboard and only then produce files.

Ask the following groups. When the interface supports structured questions, group them into 3-5 questions at a time. Otherwise ask as a markdown checklist.

### 1. Goal And Platform

Ask:

1. What is the core goal?
   - product capability demo
   - CLI / agent workflow demo
   - research result demo
   - installation tutorial
   - GitHub README / release video
   - conference / class / lab presentation
   - investor / collaborator / advisor presentation

2. `target_platform` (目标平台):
   - GitHub README
   - GitHub Release
   - YouTube
   - Bilibili
   - X / Twitter
   - Xiaohongshu
   - WeChat Channels
   - course / lab meeting / defense
   - landing page
   - local archive only

3. What should viewers remember in one sentence?

4. Need title, description, README snippet, or social post copy?

### 2. Audience And Explanation Depth

Ask:

1. `audience` (目标受众):
   - developers
   - researchers
   - advisors / PI
   - reviewers
   - open-source users
   - investors / product reviewers
   - students
   - general users

2. Familiarity level:
   - CLI
   - GitHub
   - LLM / agent workflows
   - research experiments
   - benchmark metrics
   - web apps

3. Explanation depth:
   - effect only
   - light explanation
   - developer-level explanation
   - deep technical / reproducibility explanation

4. Term handling:
   - no term explanation
   - explain core terms only
   - explain every key term once
   - bilingual terms

### 3. Format, Duration, And Versions

Ask:

1. `duration` (视频时长):
   - 15-30s teaser
   - 45-60s quick demo
   - 90-120s standard demo
   - 3-5min walkthrough
   - 8-12min tutorial
   - let material determine duration

2. `aspect_ratio` (画面比例):
   - 16:9 1920x1080
   - 16:9 4K
   - 4:3 paper / slide feel
   - 9:16 vertical
   - 1:1 square
   - multiple platform versions

3. `version_count` (版本数量):
   - one final
   - complete + short
   - GitHub + social + presentation
   - A/B style versions

4. Need thumbnail, poster frame, GIF, or contact sheet?

### 4. Source Materials

Ask:

1. What materials exist?
   - existing video
   - screenshots
   - CLI recording
   - web UI recording
   - terminal output
   - notebook
   - paper figures
   - CSV / JSON / logs
   - architecture diagram
   - README / docs
   - logo / icon
   - audio
   - subtitle file
   - need new recording

2. Material paths.

3. Can the agent record screen locally?
   - yes
   - no, existing material only
   - CLI only
   - web UI only
   - user will record manually

4. Sensitive info risk:
   - API keys
   - tokens
   - cookies
   - emails
   - private paths
   - unpublished results
   - private project names
   - paid service dashboards
   - personal messages
   - private data fields

5. Redaction policy:
   - no redaction needed
   - auto detect and propose redaction
   - user-specified redaction boxes
   - crop sensitive regions
   - re-record with fake data

### 5. Story And Evidence

Ask:

1. Desired structure:
   - pain point -> tool -> workflow -> result -> proof -> call to action
   - problem -> method -> experiment -> result -> interpretation
   - installation -> command -> output -> verification
   - before -> after
   - narrative custom

2. Show failures or only ideal path?
   - ideal path only
   - one failure and fix
   - debugging process
   - before/after comparison

3. Evidence types to show:
   - commands
   - logs
   - file paths
   - Git diff
   - test results
   - experiment metrics
   - timestamps
   - generated artifact paths
   - citations / sources

4. Need architecture diagram, file tree, timeline, or multi-agent map?

### 6. Style Preset

Offer these presets and allow mixing:

#### `paper_clean` (论文白底克制风)

Default for research/product demos.

- white or warm-white background
- thin axes, grids, separators
- restrained accent colors
- small titles, caption-like labels
- high information density
- readable chart/table/terminal evidence
- no persistent music
- no avatar by default
- slow, purposeful transitions
- best for research demos, benchmark videos, paper supplements, reproducibility proof

#### `cli_product` (CLI 精密工具风)

- terminal is the hero
- dark/light mixed backgrounds
- command highlights and focused crops
- sparse capsule captions
- no background music by default
- optional intro/outro voiceover
- best for CLI tools, agent workflows, open-source utilities

#### `launch_minimal` (极简发布风)

- product-launch structure with restraint
- larger titles than paper_clean, but no hype clutter
- 2-4 section cards
- subtle motion and clean transitions
- optional short voiceover
- optional very low music only if user approves

#### `social_punchy` (社媒快节奏风)

- faster cuts
- bold hook in first 3 seconds
- larger captions
- more aggressive zooms
- optional music and sound design
- not default for research/CLI unless user chooses it

#### `documentary` (纪录片式克制风)

- no music or very low ambience
- sparse voiceover
- longer pauses on evidence
- minimal titles
- best when trust and seriousness matter more than attention grabbing

#### `explainer_animated` (解释动画风)

- use Manim/Remotion for system diagrams
- progressive reveal
- one concept per scene
- motion explains state change
- best for architecture, algorithms, model mechanisms, multi-agent coordination diagrams

Ask follow-ups:

- Use default reference path fully, partially, or only as inspiration?
- `visual_density` (信息密度): low / medium / medium-high / high
- `motion_level` (动画强度): none / restrained / moderate / high
- `title_card_style` (标题卡风格): paper caption / CLI card / launch card / none

### 7. Captions, Voiceover, Avatar, Music

Ask:

1. `captions` (字幕):
   - none
   - chapter labels only
   - sparse key captions
   - full captions
   - bilingual
   - external SRT only

2. `voiceover` (旁白):
   - none
   - intro/outro only
   - sparse guiding narration
   - full narration
   - user-provided audio
   - TTS allowed

3. `avatar` (数字人):
   - none (default)
   - intro/outro only
   - small corner window for selected segments
   - full-time talking head

4. `music` (配乐):
   - none (default for CLI/research)
   - only subtle UI sounds
   - very low ambient
   - product launch music
   - user-provided music

5. `external_api_allowed` (是否允许外部 API):
   - no external APIs
   - TTS only
   - avatar only
   - video generation allowed
   - cloud video analysis allowed
   - ask before each paid or external action

## Preset Style Specifications

### `paper_clean`

- Background: `#ffffff`, `#fbfbf8`, or `#f7f7f2`
- Text: near black, no glow, no heavy gradients
- Accent: one cool blue plus one warm contrast at low saturation
- Typography: small caps sparingly; regular/medium weights; avoid giant marketing titles
- Lines: 1px-1.5px; charts and separators are thin
- Captions: caption-like labels, top-left or below figure, not full-width bars
- Transitions: cut, fade 0.2s-0.45s, wipe only when semantically meaningful
- Audio: no music by default; voiceover only if it clarifies
- Avatar: none by default
- Validation: all figures/terminal text readable when paused

### `cli_product`

- Background: terminal dark with restrained paper-clean title cards
- Text: terminal content remains primary
- Captions: sparse capsule captions, disappear after 1.5-3s
- Zooms: only to focus commands, agent rows, progress, output; avoid blind zooms
- Audio: no music by default; optional short voiceover
- Transitions: minimal fade; avoid flashy slides across dense text

### `launch_minimal`

- Background: simple dark or light panels
- Titles: 3-6 word section cards
- Captions: short benefit statements
- Motion: restrained ease-in/out, no particle/orb decoration
- Audio: optional low music only if approved

### `social_punchy`

- Hook-first
- Large captions
- Short shots
- Strong before/after moments
- More zooms, but validate text readability
- Music and sound effects allowed only after approval

### `documentary`

- Long enough shots to read
- Sparse captions
- Voiceover can replace captions
- No music unless user explicitly asks
- Best for serious technical or research claims

### `explainer_animated`

- Use Manim for math/graphs/state transitions
- Use Remotion or HTML-to-video for UI cards and diagrams
- Keep each animation proving one point
- Avoid generic cinematic footage

## Tool Selection Guide

Use tool layers, not one fixed tool:

- `ffmpeg`: probe, trim, crop, concat, mux, volume, frame extraction, black frame detection, final encoding
- `MoviePy`: readable local Python assembly when ffmpeg graphs become hard to maintain
- `Playwright` / `ui-demo`: web UI recording and scripted demo capture
- `Remotion`: advanced composition, captions, animated UI cards, platform variants
- `HTML-to-video` / HyperFrames-style flow: lightweight title cards and fast visual prototypes
- `Manim`: algorithms, graphs, architecture, model mechanisms, research explainers
- `VideoDB`: optional video understanding, transcript indexing, cloud timeline operations
- TTS/avatar APIs: optional only after explicit permission; never persist secrets

## Production Workflow

### Phase 0: Intake

Complete the intake. Save answers into a brief file if the task will produce files.

Recommended file:

`video_brief.md`

### Phase 1: Material Audit

Create:

- `source_inventory.md` (素材清单)
- `sensitive_info_audit.md` (敏感信息审计)
- proxy files or thumbnails if needed
- frame contact sheet for existing videos

Do not proceed if sensitive material is visible and unresolved.

### Phase 2: Storyboard And EDL

Create before editing:

- `storyboard.md` (分镜)
- `edit_decision_list.json` (剪辑决策表)
- `style_contract.md` (风格合同)

EDL entries should include:

- source file
- source in/out timestamp
- destination segment name
- crop/reframe rule
- speed rule
- caption/voiceover rule
- reason this segment exists

### Phase 3: Prototype Versions

Generate at least the requested number of versions.

Default:

- `v1_complete`: complete, readable, evidence-first
- `v2_release`: shorter and more polished

Never overwrite earlier versions.

### Phase 4: Polish

Polish only after the structure is approved or clearly acceptable.

Possible polish:

- remove unknown frames / accidental cuts
- fix dark/black frames
- reduce static holds
- improve crop positions
- reduce caption obstruction
- normalize audio if present
- refine title cards
- create poster frame or GIF

### Phase 5: Verification

Before reporting complete, run applicable checks:

- `ffprobe` duration, fps, resolution, stream check
- frame contact sheet
- black/dark frame detection
- static segment detection
- subtitle readability check
- OCR check for important text when possible
- audio loudness check if audio exists
- sensitive information re-check
- final file path and size

## Output Directory Convention

For a new project, prefer:

```text
video_project/
  00_brief/
    video_brief.md
    style_contract.md
  01_sources/
    raw/
    proxy/
  02_storyboard/
    storyboard.md
    edit_decision_list.json
  03_build_scripts/
    assemble_v1.py
    assemble_v2.py
  04_renders/
    v1_complete.mp4
    v2_release.mp4
  05_validation/
    contact_sheet.jpg
    frame_checks/
    validation_report.md
  06_assets/
    title_cards/
    captions/
    voiceover/
    thumbnails/
  README.md
```

For existing projects, follow their current directory scheme and add new versioned files without moving unrelated files.

## Review Checklist

A video is not complete until these are checked:

- The first 5 seconds communicate why the video exists.
- The viewer can identify the product/tool/result without reading a long description.
- Every crop shows the intended content.
- Dense text remains readable when paused.
- Captions do not cover important CLI output, charts, code, tables, or progress rows.
- There is no unexplained random segment.
- There are no long black frames or accidental blank title-card leads.
- Static holds are intentional and short.
- Audio, if present, does not fight the information on screen.
- The chosen style matches the intake answers.
- Final outputs are versioned and reproducible.
- External APIs, if used, are documented without exposing secrets.

## Default Decisions

When the user does not specify otherwise:

- Start with `paper_clean` or `cli_product`, not `social_punchy`.
- Do not add background music by default.
- Do not add full-time avatar by default.
- Prefer sparse captions over full captions.
- Prefer reproducible local scripts over GUI-only workflows.
- Preserve source files and intermediate versions.
- Use the default paper-style figure reference (see `examples/style-reference/`) for scientific clarity, but offer alternative presets before locking the style.

## Handoff Format

When pausing or finishing, report:

- selected style preset
- source materials used
- storyboard summary
- generated versions
- final recommended file
- validation results
- unresolved risks
- next recommended action
