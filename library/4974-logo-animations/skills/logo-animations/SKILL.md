---
name: logo-animations
description: Generate deterministic animated logos (GIF + MP4) locally from a square image with entrance, loop, faux-3D and material effects. Use for animated-logo assets, motion branding, 动态 Logo, Logo 动效, or GIF/MP4 logo requests.
---

# Logo Animations

Render deterministic logo animations locally. Every effect turns a square
logo (PNG/JPG/JPEG/WEBP) into a looping GIF and an H.264 MP4. Same input and
flags always produce frame-identical output (fixed seeds).

## Choosing an effect

`entrance` plays once and holds; `loop` cycles seamlessly; `dual` defaults to
entrance and supports `--loop`. For LogoAI-style wording, map the request as
follows: Zoom / Pop → `pop-in`, Slide Up → `slide-in`, Wipe → `wipe-reveal`,
3D Extrude → `extrude-3d`, Holographic Foil → `holographic-foil`. The six
AI-labeled looks are deterministic local approximations; they do not call a
generation service. Read [references/effects.md](references/effects.md) when
selecting among all 31 effects or explaining their behavior. For a more
cinematic cyber look, choose from `energy-scan`, `particle-assemble`,
`electric-arc`, `portal-reveal`, `laser-slice`, and `digital-dissolve`.

## Workflow

1. Confirm the input file exists and is a square bitmap. Never modify the
   source file. Reject non-square images (the script does this too).
2. Check dependencies: `python3` (≥3.10), Pillow, NumPy, `ffmpeg`, `ffprobe`.
   If missing, name the missing dependency and stop.
3. Pick the effect from the user's words (碎片/飞入 → `shatter-in`; 液体/融合 →
   `liquid-morph`; 霓虹/发光 → `neon-glow`; 弹跳 → `bounce`; 翻转 → `flip-3d`;
   故障/闪动 → `glitch-in` …). If the user doesn't specify, ask.
4. Run the unified CLI with an output base path that does not exist yet
   (no extension). Defaults: 720px, 30 fps, 3.0 s.

```bash
python3 <skill-dir>/scripts/logo_animate.py \
  "/absolute/path/logo.png" \
  "/absolute/path/output/<name>" \
  --effect <effect-name> [--size 720] [--fps 30] [--seconds 3.0] [--loop]
```

5. The script verifies its own output with FFprobe and full decodes; if it
   exits 0 the files are valid. Report both absolute paths (`.gif` and
   `.mp4`) and show the GIF inline when the environment supports it.

## Common mistakes

- `<output_base>` is a path WITHOUT extension — the script appends `.gif`/`.mp4`.
- `--size` must be a positive even number (yuv420p requirement).
- MP4 uses `--background` (auto = the logo's own corner color, or white for
  transparent logos); GIF keeps transparency.
- Effects have categories: don't promise a "looping" entrance effect —
  entrance effects hold their last frame. `--loop` only affects `dual` effects.
- Existing outputs are rejected by default. Use `--force` only when the user
  explicitly wants them replaced.
- Never overwrite the source logo; never skip verification by renaming files.
