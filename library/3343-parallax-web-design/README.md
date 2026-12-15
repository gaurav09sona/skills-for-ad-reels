# Parallax Web Design — Claude Skill

A Claude Code (and Codex) skill that bundles two related jobs that almost always overlap on premium splash work:

1. **Clone a target site** — inspect, extract design tokens, write component specs, rebuild faithfully
2. **Build the parallax** — scroll-scrubbed canvas frame sequence (the Terminal Industries pattern) with full asset pipeline

## What's in the box

| Capability | File |
|---|---|
| Pinned, checksum-verified ffmpeg install (Windows / Linux; macOS uses brew) | [`scripts/install_ffmpeg.py`](scripts/install_ffmpeg.py) |
| Video → WebP/AVIF frame sequence | [`scripts/extract_frames.py`](scripts/extract_frames.py) |
| Optimize an existing frame folder | [`scripts/optimize_frames.py`](scripts/optimize_frames.py) |
| Versioned sequence manifest (generation + validation) | [`scripts/manifest.py`](scripts/manifest.py), [`references/sequence-manifest.schema.json`](references/sequence-manifest.schema.json) |
| Playwright reconnaissance (report.json, screenshots, tokens, provenance) | [`scripts/inspect_site.py`](scripts/inspect_site.py) |
| SSRF-safe URL validation | [`scripts/security.py`](scripts/security.py) |
| React starter (`<ParallaxSplash>` + hook + typed engine) | [`templates/parallax-react/`](templates/parallax-react/) |
| Vanilla HTML/JS/CSS starter (same engine, no framework) | [`templates/parallax-vanilla/`](templates/parallax-vanilla/) |
| Zero-JS CSS scroll-driven layer template | [`templates/parallax-css-layers/`](templates/parallax-css-layers/) |
| Generated sequences from code — no source video needed (optional, Remotion) | [`templates/remotion-sequence/`](templates/remotion-sequence/), [`scripts/generate_frames.py`](scripts/generate_frames.py) |
| Framework-neutral controller contract | [`references/controller-contract.md`](references/controller-contract.md) |
| Cloning methodology | [`references/inspection-guide.md`](references/inspection-guide.md) |
| Component spec template | [`references/component-spec-template.md`](references/component-spec-template.md) |
| Browser extraction snippets | [`references/browser-extraction-snippets.md`](references/browser-extraction-snippets.md) |
| Clean-room parallax architecture | [`references/parallax-pattern.md`](references/parallax-pattern.md) |
| ffmpeg recipes | [`references/ffmpeg-frame-extraction.md`](references/ffmpeg-frame-extraction.md) |
| `TARGET.md` template | [`references/target-template.md`](references/target-template.md) |

## Install

Drop the directory into your Claude skills folder:

```bash
git clone https://github.com/FC-FUZ/parallax-web-design ~/.claude/skills/parallax-web-design
```

The skill auto-registers from `SKILL.md`. Verify with `/help skills` in Claude Code.

For Codex, mirror the path:

```bash
git clone https://github.com/FC-FUZ/parallax-web-design ~/.codex/skills/parallax-web-design
```

## When does it trigger

- "Clone this website" / "rebuild this landing page" / "make a copy of …"
- "Build a parallax splash" / "scroll-scrubbed hero" / "canvas frame sequence"
- "Recreate the Terminal Industries scroll experience"
- "Turn this video into a scroll animation"
- "Extract frames from this MP4"

## Quick start

One command. The skill auto-detects whether you handed it a URL (clone) or a video (parallax) and runs the right pipeline.

```bash
python scripts/start.py https://example.com           # clone a site
python scripts/start.py ./my-brand-video.mp4          # turn a video into a scroll splash
python scripts/start.py ./video.mp4 --polish wow      # high-end 360-frame showcase
python scripts/start.py ./my-remotion-project         # no video? render the animation from code
```

No brand video? Copy [`templates/remotion-sequence/`](templates/remotion-sequence/),
customize the scene, and point `start.py` at the folder — it renders the
frames, a designed poster, and the manifest exactly like a video build
(build-time only; nothing extra ships to the browser). Remotion is
source-available: free for individuals/teams ≤3, licensed above that.

**Polish tiers** — no need to know frame counts:

| Tier | Use for | Frames |
|---|---|---|
| `quick` | Demo / prototype | 90 |
| `standard` | Standard splash | 180 |
| `polished` *(default)* | Premium marketing page | 240 |
| `wow` | Showcase / high-end | 360 |

That's it. ffmpeg auto-installs the first time you run a video build. Playwright (for cloning) is the only thing you'll need to install yourself once: `pip install playwright && python -m playwright install chromium`.

## Talking to the agent

If you're using this skill inside Claude Code or Codex, just paste a URL or drop a video path into chat. The agent runs `start.py` for you — you never need to open a terminal. The agent is also instructed to ask exactly one plain-English question if it needs more context, never a bank of technical questions.

## Advanced — phase-by-phase control

Power users who want to tune codec quality, frame counts, batching, or do multi-page clones can call the underlying scripts directly. See [`scripts/README.md`](scripts/README.md) for individual script docs.

## Architecture

A video build produces a **versioned sequence manifest**
(`public/frames/sequence-manifest.json`) describing every generated profile
(desktop/mobile dimensions, frame counts, byte totals, decoded-memory
estimates, source hash, poster). Both starters consume that manifest — no
hardcoded frame counts or paths.

The runtime picks the safest **render mode** by progressive enhancement:

1. `canvas-sequence` — a tall scroll section drives a sticky full-viewport
   stage scrubbing the frame sequence on a `<canvas>` (real-DOM text on top).
2. `static` — poster + full semantic content: used for reduced motion,
   manifest/sequence failure, or missing canvas support. No tall pinned
   section, no sequence downloads.

A third authoring-time option, **CSS layers**
([`templates/parallax-css-layers/`](templates/parallax-css-layers/)), does
depth-style parallax with zero JavaScript via native scroll-driven CSS.

Runtime behavior (both starters, identical contract —
[`references/controller-contract.md`](references/controller-contract.md)):

- Scroll handlers only update target progress; drawing happens inside a
  single pending `requestAnimationFrame`; unchanged frames are skipped.
- Frames load through a directional sliding window (12 ahead / 4 behind,
  4 concurrent fetches) into a bounded LRU cache (defaults: 96 MB decoded
  on mobile, 192 MB on desktop). Nothing preloads eagerly; offscreen
  sequences suspend; failed frames fall back to the nearest decoded frame;
  sustained failures downgrade to the fallback profile.
- Canvas device-pixel ratio is capped at 2 (configurable); canvas size only
  changes on real layout changes.
- `prefers-reduced-motion` (and the `motionPreference` API override) is a
  complete mode: poster only, zero sequence requests, live media-query
  response. All text, navigation, and CTAs stay in the DOM.

Full spec in [`references/parallax-pattern.md`](references/parallax-pattern.md).

## Configuration (optional)

The normal workflow needs no configuration. Power users can drop a
`parallax.config.json` next to where they run `start.py`:

```json
{
  "polish": "wow",
  "format": "webp",
  "quality": 80,
  "posterFrame": 12,
  "maxOutputBytes": 31457280,
  "networkConcurrency": 4,
  "preload": { "ahead": 12, "behind": 4 },
  "dprCap": 2,
  "motion": "auto",
  "recon": { "allowPrivateNetwork": false, "trace": false }
}
```

Precedence: explicit CLI flags > `parallax.config.json` > built-in defaults.
Unknown keys and invalid values fail with actionable errors. Environment
variables can never bypass network or checksum security controls.

## Tests

```bash
python -m unittest discover -s tests -p "test_*.py"   # Python pipeline suite
npm ci && npm run lint && npm run typecheck           # lint + strict TS
npm test                                              # vitest (both starters)
npm run test:e2e                                      # Playwright fixtures
npm run build                                         # bundle + perf budgets
```

Performance budgets live in [`budgets/performance-budgets.json`](budgets/performance-budgets.json).

## ffmpeg

`scripts/install_ffmpeg.py` resolves ffmpeg in this order:

1. Tool-managed cache at `~/.cache/parallax-web-design/ffmpeg/bin/ffmpeg[.exe]`
2. System PATH (validated by actually running `ffmpeg -version`)
3. Download of a **pinned** [BtbN/FFmpeg-Builds](https://github.com/BtbN/FFmpeg-Builds/releases)
   release with committed SHA-256 checksums, verified before extraction
   (Windows / Linux). Use `--require-system` to forbid downloads entirely.

macOS: no pinned verified build exists — install with `brew install ffmpeg`.

## Asset budgets

| Tier | Frames | Desktop total | Mobile total |
|---|---|---|---|
| `quick` | 90 | <10 MiB | <6 MiB |
| `standard` | 180 | <20 MiB | <10 MiB |
| `polished` | 240 | <30 MiB | <12 MiB |
| `wow` | 360 | <50 MiB | <18 MiB |

If you blow the budget: lower quality (75-78), drop a tier, or crop tighter.

## Ethical use

- Do not bypass auth, paywalls, or bot protections
- Clone only content you are authorized to inspect and use
- Treat the output as an implementation reference, not a license transfer for brand assets, copy, or fonts
- For premium typefaces, swap in a permissively-licensed equivalent unless you own the license

## Origin

- Parallax pattern: clean-room derivation from inspection of [terminal-industries.com](https://terminal-industries.com)
- Clone methodology: extended from [Mood-Global-Services/How-to-Clone-Website](https://github.com/Mood-Global-Services/How-to-Clone-Website---Claude-Skills)
- ffmpeg binaries: [BtbN/FFmpeg-Builds](https://github.com/BtbN/FFmpeg-Builds)

## License

MIT — see [LICENSE](LICENSE).
