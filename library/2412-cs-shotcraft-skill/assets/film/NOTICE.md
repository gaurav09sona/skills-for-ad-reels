The files in this directory are adapted from
[promo-film-skill](https://github.com/whyubel1eve/promo-film-skill)
(MIT License, Copyright (c) 2026 bryc3).

They are copied into this skill so an agent can scaffold a `video/` project
without cloning a second repository. Keep this notice next to the copies.

Changes from upstream:
- `src/lib/scene.tsx` no longer imports a film-specific `story.ts`; overlap is a prop.
- `scripts/jitter-check.mjs` is added for Windows-friendly freeze-frame hashing.
