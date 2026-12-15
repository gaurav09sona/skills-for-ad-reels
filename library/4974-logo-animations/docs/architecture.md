# Architecture

LogoAnimations is a deterministic frame renderer with one command-line entry
point and one module per effect.

## Render flow

1. `logo_animate.py` validates CLI arguments and refuses accidental output
   replacement unless `--force` is present.
2. `core.load_source` accepts a square PNG, JPG, JPEG or WEBP and converts it to
   RGBA without modifying the source file.
3. `core.stage_source` centers the logo on a transparent square stage with
   motion-safe padding.
4. The selected `Effect` renders numbered RGBA PNG frames. Each effect receives
   normalized time and uses only deterministic math or a fixed seed.
5. FFmpeg encodes a transparent looping GIF and, unless `--gif-only` is used,
   an H.264/yuv420p MP4 with a resolved background color.
6. FFprobe inspects the MP4 and FFmpeg fully decodes every output before the
   command exits successfully.

## Effect contract

Each file in `skills/logo-animations/scripts/effects/` defines one
`core.Effect` subclass and registers it with `@register`.

- `entrance` effects return the pristine staged logo at `t >= 0.999`; the
  renderer holds that frame for the end of the clip.
- `loop` effects use periodic motion so `render(0)` and `render(1)` are visually
  continuous.
- `dual` effects use entrance timing by default and switch behavior when the
  CLI receives `--loop`.

`effects.LOGOAI_REFERENCE_PRESETS` is data, not rendering logic. It maps the 16
public preset labels to local implementations while keeping old CLI names
stable. The AI-labeled looks are local approximations built with Pillow and
NumPy; the project contains no third-party model or service dependency.

## Repository boundaries

- `skills/logo-animations/SKILL.md` is the canonical agent instruction file.
- `skills/logo-animations/references/effects.md` owns the effect catalog.
- `skills/logo-animations/agents/openai.yaml` owns Codex UI metadata.
- `AGENTS.md`, `.cursor/rules/` and the root `SKILL.md` are compatibility entry
  points that route tools to the canonical skill.
- `skills/logo-animations/tests/test_core.py` verifies registry coverage,
  determinism, timing contracts, media encoding and overwrite safety.
- `.github/workflows/ci.yml` runs those contracts on supported Python versions
  with FFmpeg installed.
