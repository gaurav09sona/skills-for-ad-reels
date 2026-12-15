# AGENTS.md — LogoAnimations

Deterministic logo animation library: turn a square logo into looping GIF +
MP4 with 31 motion effects, including 16 local presets mapped to LogoAI's
public animated-logo catalog. Canonical skill:
[skills/logo-animations/SKILL.md](skills/logo-animations/SKILL.md).

## Requirements

- Python ≥ 3.10 with Pillow and NumPy
- FFmpeg + FFprobe on PATH

## Usage

```bash
python3 skills/logo-animations/scripts/logo_animate.py \
  <square-logo.(png|jpg|jpeg|webp)> <output-base> \
  --effect <name> [--size 720] [--fps 30] [--seconds 3.0] \
  [--background auto] [--loop] [--gif-only] [--force] [--list-effects]
```

- `--effect` includes fade-in, pop-in, slide-in, rotate-in, bounce,
  wipe-reveal, pulse, swing-in, blur-in, roll-in, liquid-morph, extrude-3d,
  glitch-in, shatter-in, holographic-foil and flip-3d, plus 15 extensions (see
  [skills/logo-animations/references/effects.md](skills/logo-animations/references/effects.md)).
- The cyber pack adds energy-scan, particle-assemble, electric-arc,
  portal-reveal, laser-slice and digital-dissolve.
- `<output-base>` is a path without extension; the script writes
  `<output-base>.gif` and `<output-base>.mp4` (`--gif-only` skips MP4).
- Output is deterministic (fixed seeds). The script verifies output with
  FFprobe and full decodes before exiting 0.
- Never modify the source image. Reject non-square inputs; do not stretch.
- Existing outputs are preserved unless the user explicitly passes `--force`.

## For agents

When the user asks to animate a logo (animated logo, logo GIF/MP4, 动态 Logo,
Logo 动画), read `skills/logo-animations/SKILL.md`, choose an effect from the
catalog (ask if unspecified), run the CLI, then report both output paths.
