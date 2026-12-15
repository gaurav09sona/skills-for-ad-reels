# Changelog

## 3.0.0

- Repackaged as a host-neutral skill: removed host-specific manifests and app-specific runtime paths.
- Added Windows, Linux, and macOS per-user config/runtime locations.
- Added macOS CPU support and experimental Apple Silicon MPS device selection.
- `index`, `catalog`, `compile`, and `render` no longer require the ML runtime; only `analyze` does.
- Added agent-driven dependency checks and per-platform install guidance.
- Added `package_skill.py` for local validation and zip creation.
- Added unit tests for paths, device selection, frontmatter, and portability.
- Added manual SkillHub upload and macOS reference docs.

## 2.0.0

- Director-mode workflow: the LLM authors `director_timeline.json`; local code compiles and renders it.
- Removed algorithmic planning and one-command generation.
