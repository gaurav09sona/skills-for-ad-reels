<div align="center">

<img src="logo.png" alt="LogoAnimations" width="140"/>

# LogoAnimations

**31 deterministic logo animations → GIF + MP4.**
Pure Python + FFmpeg, fully offline, frame-identical on every run.

English | [简体中文](README.zh-CN.md)

![License](https://img.shields.io/badge/license-MIT-green)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![FFmpeg](https://img.shields.io/badge/ffmpeg-required-orange)
![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen)

</div>

## Why

- **Deterministic** — fixed seeds mean the same input and flags always render a pixel-identical animation. Great for CI, regenerating assets, and agent workflows.
- **Offline & local** — no cloud, no accounts, no uploads. Your logo never leaves your machine.
- **Agent-friendly** — ships as a [skill](#use-with-ai-agents) for Claude Code, Codex and Cursor: describe the motion you want, get verified GIF/MP4 files.
- **Presentation-ready** — GIFs keep transparency; MP4s use your logo's own background color (auto-detected) so they blend seamlessly.

## LogoAI reference presets

The library maps all 16 names currently shown in
[LogoAI's animated-logo catalog](https://www.logoai.com/design/animated-logo)
to local deterministic effects. The ten basic presets reproduce the same
motion idea and timing style. The six AI-labeled presets use transparent,
repeatable Pillow/NumPy approximations—no API key, upload or generation fee.

| LogoAI label | Local effect | Implementation |
|---|---|---|
| Fade In / Zoom-Pop / Slide Up | `fade-in` / `pop-in` / `slide-in` | local motion |
| Rotate In / Bounce / Wipe | `rotate-in` / `bounce` / `wipe-reveal` | local motion |
| Pulse / Swing In / Blur In / Roll In | `pulse` / `swing-in` / `blur-in` / `roll-in` | local motion |
| Liquid Morph / 3D Extrude / Glitch In | `liquid-morph` / `extrude-3d` / `glitch-in` | local approximation |
| Shatter In / Holographic Foil / 3D Flip | `shatter-in` / `holographic-foil` / `flip-3d` | local approximation |

LogoAI is a reference for preset naming and motion direction; this independent
open-source project does not include LogoAI code, models or assets.

## Preview

### Cyber cinematic pack

| | | |
|---|---|---|
| ![energy-scan](skills/logo-animations/assets/previews/energy-scan.gif) | ![particle-assemble](skills/logo-animations/assets/previews/particle-assemble.gif) | ![electric-arc](skills/logo-animations/assets/previews/electric-arc.gif) |
| *energy-scan · 能量扫描* | *particle-assemble · 粒子聚合* | *electric-arc · 电弧环绕* |
| ![portal-reveal](skills/logo-animations/assets/previews/portal-reveal.gif) | ![laser-slice](skills/logo-animations/assets/previews/laser-slice.gif) | ![digital-dissolve](skills/logo-animations/assets/previews/digital-dissolve.gif) |
| *portal-reveal · 传送门显现* | *laser-slice · 激光切片* | *digital-dissolve · 数字溶解* |

### Entrance — plays once, holds the final frame

| | | |
|---|---|---|
| ![fade-in](skills/logo-animations/assets/previews/fade-in.gif) | ![zoom-in](skills/logo-animations/assets/previews/zoom-in.gif) | ![pop-in](skills/logo-animations/assets/previews/pop-in.gif) |
| *fade-in · 淡入* | *zoom-in · 缩放进入* | *pop-in · 弹性弹出* |
| ![blur-in](skills/logo-animations/assets/previews/blur-in.gif) | ![slide-in](skills/logo-animations/assets/previews/slide-in.gif) | ![wipe-reveal](skills/logo-animations/assets/previews/wipe-reveal.gif) |
| *blur-in · 模糊聚焦* | *slide-in · 弹性滑入* | *wipe-reveal · 光边擦除* |
| ![glitch-in](skills/logo-animations/assets/previews/glitch-in.gif) | ![shatter-in](skills/logo-animations/assets/previews/shatter-in.gif) | ![liquid-morph](skills/logo-animations/assets/previews/liquid-morph.gif) |
| *glitch-in · 故障闪入* | *shatter-in · 碎片聚合* | *liquid-morph · 液体融合* |
| ![rotate-in](skills/logo-animations/assets/previews/rotate-in.gif) | ![swing-in](skills/logo-animations/assets/previews/swing-in.gif) | ![roll-in](skills/logo-animations/assets/previews/roll-in.gif) |
| *rotate-in · 旋转进入* | *swing-in · 摆动进入* | *roll-in · 滚动进入* |
| ![extrude-3d](skills/logo-animations/assets/previews/extrude-3d.gif) | | |
| *extrude-3d · 3D 挤出* | | |

### Loop — seamless cycle

| | | |
|---|---|---|
| ![neon-glow](skills/logo-animations/assets/previews/neon-glow.gif) | ![shimmer](skills/logo-animations/assets/previews/shimmer.gif) | ![pulse](skills/logo-animations/assets/previews/pulse.gif) |
| *neon-glow · 霓虹呼吸* | *shimmer · 光泽扫过* | *pulse · 脉冲* |
| ![shake](skills/logo-animations/assets/previews/shake.gif) | ![float](skills/logo-animations/assets/previews/float.gif) | ![spin](skills/logo-animations/assets/previews/spin.gif) |
| *shake · 抖动* | *float · 悬浮* | *spin · 旋转* |
| ![swing](skills/logo-animations/assets/previews/swing.gif) | ![orbit](skills/logo-animations/assets/previews/orbit.gif) | ![ripple](skills/logo-animations/assets/previews/ripple.gif) |
| *swing · 摇摆* | *orbit · 环绕光轨* | *ripple · 涟漪扩散* |
| ![holographic-foil](skills/logo-animations/assets/previews/holographic-foil.gif) | | |
| *holographic-foil · 全息箔* | | |

### Dual — entrance by default, `--loop` for a repeating cycle

| | |
|---|---|
| ![bounce](skills/logo-animations/assets/previews/bounce.gif) | ![flip-3d](skills/logo-animations/assets/previews/flip-3d.gif) |
| *bounce · 弹跳* | *flip-3d · 3D 翻转* |

## Quick Start

Requirements: **Python ≥ 3.10** with Pillow + NumPy, and **FFmpeg** (with FFprobe).

```bash
# check dependencies
python3 -m pip install -r requirements.txt
python3 -c "import PIL, numpy; print('deps ok')"
ffmpeg -version

# render your first animation
git clone https://github.com/<owner>/LogoAnimations && cd LogoAnimations
python3 skills/logo-animations/scripts/logo_animate.py \
  examples/logo.png /tmp/demo --effect neon-glow
# → /tmp/demo.gif + /tmp/demo.mp4
```

## CLI Reference

```
logo_animate.py <source> <output_base> [flags]
```

| Flag | Default | Description |
|---|---|---|
| `source` | required | Square PNG / JPG / JPEG / WEBP (non-square is rejected, never stretched) |
| `output_base` | required | Output path **without extension**; writes `<base>.gif` + `<base>.mp4` |
| `--effect` | required | One of the 31 effect names |
| `--size` | `720` | Output edge length, positive even number (yuv420p) |
| `--fps` | `30` | Frames per second |
| `--seconds` | `3.0` | Duration; entrance effects animate for ~73% and hold the rest |
| `--background` | `auto` | MP4 background: `auto` / `black` / `white` / `#RRGGBB` |
| `--loop` | off | Render `dual` effects as a repeating cycle |
| `--gif-only` | off | Skip the MP4 |
| `--force` | off | Replace existing GIF/MP4 outputs |
| `--list-effects` | — | List all effects with categories |

Every run self-verifies with FFprobe (codec, dimensions, frame count, duration) plus a full decode before exiting 0.

## Use with AI Agents

The repo is laid out as a standard skill package:

**Claude Code**

```bash
# option A: install as a personal skill
npx skills add <owner>/LogoAnimations
# option B: manual
cp -r skills/logo-animations ~/.claude/skills/
```

Then: *"用 logo-animations 给这个 logo 加一个霓虹呼吸动画"* or *"animate this logo with a glitch reveal"*.

**Codex** — open the repo (or point your workspace at it): `AGENTS.md` is picked up automatically, and `skills/logo-animations/agents/openai.yaml` registers the skill card.

**Cursor** — `AGENTS.md` is read automatically; `.cursor/rules/logo-animations.mdc` activates whenever you ask for logo animation work.

## Project Layout

```
LogoAnimations/
├── README.md / README.zh-CN.md     # this file (EN / 中文)
├── AGENTS.md                       # Codex / Cursor entry point
├── SKILL.md                        # compat pointer to skills/
├── requirements.txt                # Python runtime dependencies
├── .github/workflows/ci.yml        # Python + FFmpeg contract tests
├── docs/architecture.md            # renderer and effect contracts
├── .cursor/rules/logo-animations.mdc
├── logo.png                        # project logo
├── examples/logo.png               # sample input for quick start
└── skills/logo-animations/
    ├── SKILL.md                    # canonical skill
    ├── agents/openai.yaml          # Codex skill card
    ├── scripts/
    │   ├── logo_animate.py         # unified CLI
    │   ├── core.py                 # shared pipeline (easing, encode, verify)
    │   ├── effects/                # 31 focused effect modules
    │   └── generate_previews.py    # regenerate the preview GIFs
    ├── references/effects.md       # effect catalog
    ├── tests/                      # contract tests (unittest)
    └── assets/previews/            # preview GIFs
```

## Contributing

New effects are welcome! An effect is a single module in
`skills/logo-animations/scripts/effects/` that subclasses `core.Effect`
(sets `name`, `name_zh`, `category`), implements `render(staged, t, ...)`,
and registers itself with `@register`. Contract tests
(`python3 -m unittest discover tests` from `skills/logo-animations/`) enforce
the rest: entrance effects must hold their final frame, loop effects must be
seamless, and output must pass FFprobe verification. Open a PR with a preview
GIF rendered from `examples/logo.png`.

The component boundaries and effect contract are documented in
[docs/architecture.md](docs/architecture.md).

## License

[MIT](LICENSE) © 2026 Josh.Lu
