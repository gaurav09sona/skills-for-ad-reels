# Contributing

## Setup

```bash
# Python (stdlib-only for pipeline scripts; Playwright for recon)
pip install playwright && python -m playwright install chromium

# Node dev tooling (tests/typecheck only — starters have zero runtime deps)
npm ci
npx playwright install chromium
```

## Test commands

```bash
python -m unittest discover -s tests -p "test_*.py"   # Python suite
npm run lint            # template syntax + banned-dependency lint + tsc
npm run typecheck       # TypeScript strict check
npm test                # vitest behavioral suite (both starters)
npm run test:e2e        # Playwright fixture tests (local, deterministic)
npm run build           # bundle check + performance budget enforcement
```

## Ground rules

- `scripts/profiles.py` is the single source of truth for polish tiers.
  Update it and the docs together; `tests/test_docs_consistency.py` fails on
  drift.
- Pipeline scripts stay stdlib-only (`inspect_site.py` may use Playwright).
- Starters must not gain runtime dependencies — no GSAP, Lenis, Framer
  Motion, analytics, or telemetry (`npm run lint` enforces this).
- Behavioral changes to one starter must land in both; both run the same
  vitest suite (`tests/js/behavior.shared.ts`) and Playwright fixtures.
- Never weaken URL-safety, checksum, or extraction protections to make a
  feature work. See SECURITY.md.
- Keep generated output deterministic for identical source + configuration.

## Release checklist (target: v0.2.0 pre-release)

1. `git status` clean; all CI jobs green on `main`.
2. All commands in the Test commands section pass locally.
3. One real video build: `python scripts/start.py fixture.mp4 --output /tmp/x`
   produces a manifest that `python scripts/manifest.py <path>` accepts.
4. CHANGELOG.md updated; version bumped in `scripts/manifest.py`
   (`GENERATOR_VERSION`) and `package.json` — they must match.
5. FFmpeg pins reviewed (`scripts/install_ffmpeg.py`): tag still available,
   checksums match the release's `checksums.sha256`.
6. No generated media, traces, fixtures, or secrets staged
   (`git diff --stat` review).
7. Tag: `git tag -a v0.2.0 -m "v0.2.0"` — pushing the tag and creating the
   GitHub release requires explicit maintainer authorization.

## Compatibility matrix

| Component | Supported |
|---|---|
| Python | 3.10 – 3.13 (CI-tested), Windows / macOS / Linux |
| Node (dev tooling only) | 20+ |
| Manifest schema | v1 — consumers must ignore unknown keys |
| Canvas sequence starters | All evergreen browsers (createImageBitmap with HTMLImageElement fallback) |
| CSS layers template | Scroll-driven animations: Chrome/Edge 115+, Safari 26+, Firefox behind flag — everyone else gets the static hero |
| Reduced motion | All modes, all supported browsers |
