# Security Policy

## No credentials in this repository

This repository is a public-facing open-source project and must never contain
API keys, tokens, passwords, cookies, or any other credentials — in code,
configuration, examples, documentation, or commit history.

- `.gitignore` excludes `.env` and `.env.*`; keep local secrets out of the
  repository entirely.
- Example specs and prompts must not embed real provider tokens or endpoint
  credentials.
- If you accidentally commit a secret, rotate it immediately, remove it from
  the branch, and report it (below) so the history can be scrubbed.

## Reporting a vulnerability

Please report security issues by opening a GitHub issue on this repository
with the label `security`. Include:

- A clear description of the issue and its impact.
- Steps to reproduce (or a minimal example).
- Affected files or code paths, if known.
- Any suggested fix, if you have one.

Do not include live credentials in the report. For issues involving leaked
secrets, mention that in the report so maintainers can prioritize history
scrubbing.

## Dependency policy

- Runtime dependencies are minimal by design: `PyYAML` and `jsonschema`
  (see `pyproject.toml`). Dev dependencies: `pytest`, `ruff`.
- Dependencies are pinned to compatible ranges, not exact versions, so
  security fixes from upstream releases are picked up by `pip install` on
  normal upgrade cycles.
- CI installs from `pyproject.toml` on every push/PR (see
  `.github/workflows/ci.yml`), so dependency breakage is caught early.
- Do not add new runtime dependencies without discussing them in the PR:
  this project's attack surface is intentionally small, and it holds no
  credentials by design.

## Scope

This repository contains no model weights, no vendor SDK code, no API
endpoints, and no secrets. Security-relevant concerns are limited to:

- Malicious content in examples or docs (e.g., prompt injection or
  misleading source URLs).
- Supply-chain issues in the (deliberately tiny) dependency set.
- CI workflow tampering (actions are pinned to commit SHAs; see the
  workflow file).
