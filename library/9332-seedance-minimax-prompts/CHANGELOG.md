# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-08-19

Initial release — P0 scope.

### Added

- **Dual-model agent skills** — `skills/seedance-2.5/SKILL.md` and
  `skills/minimax-h3/SKILL.md`, usable from Codex, Claude Code, Cursor and any
  file-reading agent; plus the top-level router skill `SKILL.md`.
- **Unified VideoProjectSpec protocol** — `schemas/video-project.schema.json`
  with the companion `shot-plan.schema.json`, `reference-manifest.schema.json`
  and `generation-request.schema.json`.
- **Prompt compilers** — `src/ai_video_director/compilers/seedance_25.py`
  (text-to-video, image-to-video, video-extension, video-edit) and
  `src/ai_video_director/compilers/minimax_h3.py` (text-to-video, first-frame,
  last-frame, first-last-frame, ref2va), behind the `route()` entry point.
- **Validators** — schema validation plus per-model hard constraints:
  Seedance 2.5 at most 30 s per generation with at most two extensions;
  MiniMax H3 strictly 4–15 s; Ref2VA file limits (<= 9 images, <= 3 videos,
  <= 3 audio, <= 12 files total) and measured video/audio reference duration
  limits (2–15 s each, <= 15 s per media kind). Violations raise
  `ValidationError`; nothing is silently clamped.
- **Source registry** — `sources/official-sources.yaml` and
  `sources/third-party-providers.yaml`, all entries with `verified_at`
  dates, plus `source_registry.check_recency()` staleness checks.
- **12 golden examples** — 6 per model under `examples/`, each with a
  validated `spec.yaml` and a compiled `prompt.txt` that round-trips through
  the compiler.
- **Tests** — 80 pytest cases covering compilers, router, validators and the
  source registry; `ruff check src tests evals` clean.
- **Docs and licensing** — `README.md`, `README.en.md`, `llms.txt`,
  `CONTRIBUTING.md`, `SECURITY.md`, `docs/architecture.md`,
  `docs/license-audit.md`, `THIRD_PARTY_SOURCES.md`, `NOTICE.md`, MIT `LICENSE`
  for code/schemas/scripts and CC BY 4.0 `LICENSE-CONTENT` for
  documentation/examples/storyboards.
- **CI** — `.github/workflows/ci.yml`: pytest, ruff, schema/example
  validation, and markdown link checking on push/PR to `main`.
