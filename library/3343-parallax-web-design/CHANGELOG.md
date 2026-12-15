# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project
adheres to [Semantic Versioning](https://semver.org/):

- **MAJOR** — breaking changes to the manifest schema, controller contract,
  CLI invocations, or template structure.
- **MINOR** — new capabilities that keep existing invocations and manifests
  working (the manifest schema is forward-compatible: consumers ignore
  unknown keys).
- **PATCH** — fixes and documentation.

## [Unreleased]

### Added
- **Generated sequences (no source video)**: `templates/remotion-sequence/`
  starter composition + `scripts/generate_frames.py`; `start.py` now accepts
  a Remotion project directory and renders both profiles, a designed poster
  frame (~35% progress), and the standard manifest. Build-time only; Remotion
  licensing note documented.
- **Motion-craft rules** in `references/parallax-pattern.md` (no linear
  easing for timed motion, multi-property entrances, staggering, depth via
  differential drift, breathing idle elements, five-layer stacks, one theme
  object, scrub-vs-reveal distinction, determinism), applied to the CSS-layers
  template (eased two-property copy reveal).

## [0.2.0] — 2026-08-13 (pre-release; not yet tagged)

### Added
- **Versioned sequence manifests** (`references/sequence-manifest.schema.json`,
  generated at `public/frames/sequence-manifest.json`): source SHA-256,
  FFmpeg version, per-profile frame metadata, decoded-memory estimates,
  integrity data. Generated atomically; never written after a failed build.
- **Adaptive rendering engine** in both starters: manifest-driven, one
  pending `requestAnimationFrame`, directional sliding-window loader with a
  bounded LRU decoded cache (96 MB mobile / 192 MB desktop defaults),
  4-fetch concurrency cap, AbortController cancellation, retry limits,
  nearest-decoded fallback, sustained-failure profile downgrade, offscreen
  suspension, DPR cap (default 2), full teardown.
- **Reduced motion as a complete mode** (`motionPreference: auto|full|reduced`):
  poster only, zero sequence downloads, no tall pinned section, live
  media-query response.
- **CSS scroll-driven layer template** (`templates/parallax-css-layers/`):
  zero-JS native `view-timeline` parallax with static fallback.
- **Expanded reconnaissance**: `report.json`, aria snapshots, animation and
  scroll-section inventories, redirect-chain validation, provenance report,
  `--browser/--trace/--aria-snapshot/--timeout/--max-download-bytes/
  --allow-private-network/--redact/--user-agent/--scroll-steps`.
- **Security**: SSRF-safe URL validation, pinned + SHA-256-verified FFmpeg
  artifacts, safe archive extraction, subprocess timeouts, source-video
  magic-byte validation, `--require-system` opt-out.
- **Project config** (`parallax.config.json`, optional) with CLI > config >
  defaults precedence and actionable validation errors.
- **Quality gates**: Python unittest suite, vitest behavioral suite run
  against both starter implementations, Playwright e2e on deterministic
  local fixtures, performance budgets (`budgets/performance-budgets.json`),
  multi-OS CI.
- New `start.py` flags: `--profile`, `--poster-frame`, `--max-output-bytes`,
  `--contact-sheet`, `--force`, `--dry-run`, `--config`, `--format`,
  `--quality`, `--max-source-bytes`.

### Changed
- Canonical polish profiles centralized in `scripts/profiles.py`
  (quick=90, standard=180, polished=240 default, wow=360); documentation
  drift is now test-enforced.
- Starters consume the sequence manifest instead of hardcoded frame-set
  config; the React hook wraps a framework-neutral controller
  (`references/controller-contract.md`).
- `start.py` reuses identical previous builds unless `--force`, and ends
  with a plain-language summary.

### Fixed
- `start.py` docstring claimed `standard` was the default and referenced
  retired tier names/frame counts.
- Reduced-motion fallback is now actually implemented (previously the React
  starter could unmount the poster and hide the canvas simultaneously).

## [0.1.0] — initial skill bundle
- Playwright recon, ffmpeg pipeline, React + vanilla starters, references.
