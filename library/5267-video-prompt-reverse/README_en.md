# video-prompt-reverse

**Video Prompt Reverse** is a pure-Markdown, zero-code engineer that reverse-engineers a
video (or a rough idea) into professional, reproducible, *stunning* AI video prompts. It
treats **motion design** (camera, timing, subject motion, physics) as a first-class dimension
that open-source rivals ignore, then layers a **cinematic enhancement** pass on top of a
faithful reconstruction — plus a video-specific negative library, cross-shot consistency
anchors, and an iterate-to-perfect loop. Works natively across Kling, Jimeng, Hailuo,
CogVideoX, Wan, Sora, Runway, Veo 3, Luma, Pika and 10+ engines.

- 🎬 **Motion design as first-class**: camera / timing / subject motion / continuity
- ✨ **Cinematic enhancement layer**: cinematic, cyberpunk, guofeng, 14+ styles + director presets
- 🚫 **Video-specific negatives**: morphing / flicker / identity drift / text drift
- 🔗 **Consistency anchors**: keep multi-shot storyboards from breaking
- 🔁 **Iterate loop**: diagnosis matrix → segment rebirth → seed lock → model routing
- 🌏 **10+ platform syntax, China-first**
- 📋 **Pure Markdown, zero code, paste into any long-instruction AI tool** (WorkBuddy / Cursor / Claude Code / Codex)
- 🛡️ **Responsible boundaries**: built-in anti-deepfake guardrails (no cloning identifiable people / minor down-weighting / no impersonation prompts)

---

## What it does

- **Faithful version**: Reverse the source (visuals + motion + audio), breaking down "what's in the video and how it moves".
- **Stunning enhancement**: Layer motion design, cinematic camera work, color grading, dynamic pacing, and negative constraints to produce prompts "better looking than the original".
- **3 variants + platform adaptation**: Three differentiated stunning directions, transpiled into native syntax for Kling / Jimeng / Hailuo / CogVideoX / Tongyi Wanxiang / Sora / Runway / Veo3 / Luma / Pika.
- **Iteration loop**: When unsatisfied, locate the failing dimension via a diagnosis matrix, regenerate only that shot, lock the seed — cheap and precise fixes.
- **Multi-shot storyboard**: Consistency anchors keep a series of shots from breaking.

---

## Differentiation (vs. open source)

Most open-source counterparts only "extract frames + describe the picture" — **they don't describe motion, don't do stunning enhancement, and have no iteration loop**. This skill makes "motion design" a first-class dimension, with a unique stunning-enhancement layer + video-specific negative vocabulary + consistency anchors.

---

## Installation (install level is up to you — not enforced)

> ⚠️ This skill does NOT require installation at any specific level. Pick **any one** of the following based on your own needs.

### 1. WorkBuddy (project-level; we recommend NOT global)
- Project-level auto-load: copy this folder to `{workspace}/.workbuddy/skills/video-prompt-reverse/`
- Or paste the full `SKILL.md` into a conversation as a long instruction
- The author keeps it only at project level locally, **not in global `~/.workbuddy/skills/`**

### 2. Cursor
- Import as a Rule: copy `SKILL.md` to `.cursor/rules/video-prompt-reverse.mdc`
- Or use as a Command

### 3. Claude Code
- Copy to `~/.claude/skills/video-prompt-reverse/`
- Or paste `SKILL.md` into `CLAUDE.md`

### 4. Codex
- Copy to `~/.codex/skills/video-prompt-reverse/`

### 5. Any AI tool (chat / long instruction)
- Paste the full `SKILL.md` as a system instruction or long prompt

---

## Quick start (beginner mode)

1. Paste your video (or extract frames first, see below)
2. Say: "give me a stunning version"
3. Copy the output prompt into a video generator
4. If unsatisfied, say "the camera is too shaky" → AI maps it to the diagnosis dimension and fixes it

> For long videos or chat tools that can't ingest video natively, use the inline ffmpeg commands in `references/templates.md` to extract keyframes first.

---

## File structure

```
video-prompt-reverse/
├── SKILL.md                  Core (self-contained, pasteable alone)
├── references/
│   ├── video-dimensions.md   Shot/motion/lens/color/dynamics/audio/physics dimensions
│   ├── enhancement-vocab.md  Stunning vocab + video negative vocab + director-style presets
│   ├── platform-guides.md    Domestic & intl model syntax + native control mapping
│   ├── templates.md          Copy-ready reverse + enhance + iteration + storyboard templates
│   └── diagnosis-matrix.md   Iteration-loop diagnosis matrix & fix scripts
├── assets/
│   └── analysis-form.md      Structured video analysis skeleton
├── README.md / README_en.md  Install guides (all methods, level is your choice)
└── LICENSE                   MIT
```

---

## Target users

- **Core**: Creators / ops / e-commerce folks who want stunning video but don't know how to write prompts (non-professional)
- **Advanced**: Pro teams needing storyboards, consistency anchors, native control parameter-level guidance
- **Cross-tool users**: People switching between WorkBuddy / Cursor / Claude Code / Codex / any long-instruction tool

**Non-targets**: Engineers wanting extraction pipelines / batch-generation scripts (this skill is pure Markdown, zero code, and contains no such scripts).

---

## Version & updates

- **v1.2.0**: End-to-end example + polish. New `references/example.md` full few-shot (video → 9-block output); trimmed frontmatter description to trigger-focused; merged duplicate pre-delivery self-check into Step 7; added "when not to use" negative triggers + ffmpeg fallback; `platform-guides.md` publish-date stamp.
- **v1.1.0**: Responsible guardrails (anti-deepfake: real person / minor), dual-anchor consistency, reconstruction density discipline, pre-delivery self-check. See `GITHUB_RELEASE.md`, tag `v1.1.0`.
- Pure Markdown, zero code — upgrades are doc-only, no build step.

## License

MIT — free to use, modify, and redistribute, including commercially, while retaining the copyright notice.
