# Scripts

Helpers for the parallax-web-design skill. All are stdlib-only Python except
`inspect_site.py` (Playwright).

## start.py — frictionless entry point

Use this first. Auto-detects URL vs video file and runs the appropriate
pipeline with sensible defaults.

```bash
python start.py https://example.com                         # clone mode -> recon
python start.py ./brand-video.mp4                            # parallax mode -> frames + manifest + templates
python start.py ./video.mp4 --polish wow                     # 360 frames for high-end showcase
python start.py ./video.mp4 --output ./my-splash --polish quick    # 90-frame quick demo
```

**Polish tiers** (no need to know frame counts; canonical source:
`profiles.py`):

| Tier | What it means | Frame count |
|---|---|---|
| `quick` | Quick demo / prototype | 90 |
| `standard` | Standard splash | 180 |
| `polished` | **Default** — premium marketing page | 240 |
| `wow` | High-end showcase | 360 |

A video build validates the source (magic bytes + size limit), extracts the
desktop and mobile profiles, picks a poster, and writes
`public/frames/sequence-manifest.json` atomically — the manifest never
claims success for a failed build. Re-running with the same video and
settings reuses the existing build (`--force` rebuilds).

Advanced flags (never required): `--profile desktop|mobile` (repeatable),
`--poster-frame N`, `--max-output-bytes N`, `--max-source-bytes N`,
`--contact-sheet`, `--format webp|avif|jpg|png`, `--quality N`, `--force`,
`--dry-run`, `--config path/to/parallax.config.json`.

## profiles.py / config.py / manifest.py / media_probe.py / security.py

Shared modules (not usually invoked directly):

- `profiles.py` — canonical polish tiers + output profiles. The only place
  tier values are defined; docs drift is test-enforced.
- `config.py` — optional `parallax.config.json` loading with validation.
  Precedence: CLI > config > defaults.
- `manifest.py` — manifest build/validate/atomic-write. Also a CLI:
  `python manifest.py public/frames/sequence-manifest.json` validates an
  existing manifest against `references/sequence-manifest.schema.json`.
- `media_probe.py` — ffprobe wrapper, source-video validation, stdlib
  PNG/JPEG/WebP dimension sniffing.
- `security.py` — SSRF-safe URL validation used by recon.

## generate_frames.py

Generated-sequence pipeline: render scroll-scrub frames **from code** (a
Remotion project) instead of a video. Normally driven by `start.py`, which
auto-detects a Remotion project directory:

```bash
python start.py ./my-remotion-project --output ./my-splash --polish polished
```

Renders `SplashDesktop` (1920x1080) and `SplashMobile` (1080x1920) at the
tier's frame count, renders a designed poster frame (~35% progress; override
with `--poster-frame`), compresses to WebP via ffmpeg, and writes the same
manifest as a video build. The manifest's source hash covers the project's
source files, so unchanged compositions reuse existing builds.

Starter project: `templates/remotion-sequence/` (see its README for the
scrub-scene design rules and the Remotion licensing note). Requires Node;
build-time only — nothing Remotion-related ships to the browser.

## install_ffmpeg.py

Pinned, checksum-verified ffmpeg resolver. Order:

1. Tool-managed cache at `~/.cache/parallax-web-design/ffmpeg/bin/ffmpeg[.exe]`
2. System PATH (must actually run)
3. Pinned BtbN/FFmpeg-Builds artifact — SHA-256 verified before extraction;
   safe archive handling; atomic install; nothing unverified is executed

macOS users: no pinned verified build — `brew install ffmpeg`.

```bash
python install_ffmpeg.py                  # ensure available; print path + origin
python install_ffmpeg.py --which          # print resolved path or "(not installed)"
python install_ffmpeg.py --reinstall      # force fresh verified download
python install_ffmpeg.py --require-system # never download; require system ffmpeg
```

## extract_frames.py

Video → numbered frame sequence. Wraps ffmpeg; uses uniform sampling so
`--count` is the final frame count, regardless of source FPS.

```bash
python extract_frames.py source.mp4 ./out/desktop --count 240 --width 1920
python extract_frames.py source.mp4 ./out/mobile  --count 240 --width 1080 --height 1920
```

Format defaults to `webp` quality 82. Use `--format avif --quality 28` for
AVIF (CRF, lower is better).

Output: `frame_0001.webp`, `frame_0002.webp`, …

## optimize_frames.py

Recompress / resize an *existing* frame folder. Same flags as
`extract_frames.py` minus `--count`. Use when the user already has frames
from After Effects or another exporter.

```bash
python optimize_frames.py ./raw ./out/desktop --width 1920 --format webp --quality 80
python optimize_frames.py ./raw ./out/mobile  --width 1080 --height 1920 --format webp --quality 78
```

## inspect_site.py

Playwright-driven reconnaissance. Writes (preserved outputs first):

- `<out>/design-references/original-{desktop,tablet,mobile}.png`
- `<out>/research/snapshot-{viewport}.json` — computed styles + assets
- `<out>/research/DESIGN_TOKENS.md`
- `<out>/research/network-manifest.json`
- `<out>/research/console-errors.txt`
- `<out>/research/report.json` — full machine-readable evidence (browser
  versions, redirect chain, headings, landmarks, animation inventories,
  canvas/video/sticky inventories, scroll sections, network bytes/MIME/cache,
  failed requests, CSP violations, mixed content)
- `<out>/research/PROVENANCE.md` — clean-room classification + warnings
- `<out>/design-references/progress-*.png` — scroll-progress screenshots
- `--aria-snapshot` → `aria-snapshot-*.txt`; `--trace` → `trace-*.zip`

```bash
pip install playwright && python -m playwright install chromium   # one-time
python inspect_site.py https://example.com ./docs
python inspect_site.py https://example.com ./docs --browser all --trace --aria-snapshot
```

Safety: http/https only, no embedded credentials, private/loopback/metadata
addresses blocked unless `--allow-private-network`, redirects revalidated,
`--max-download-bytes` caps fetching, executables are never downloaded.
Other options: `--timeout`, `--max-pages`, `--redact`, `--user-agent`,
`--wait-after-load`, `--scroll-steps`, `--viewports`.
