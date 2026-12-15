# Remotion sequence generator

Renders a scroll-scrub frame sequence **from code** — for users who have no
brand video. This is a build-time generator only: Remotion never ships to the
browser; the output is the same numbered-frame + manifest layout the video
pipeline produces, consumed by the same starters.

## How the pipeline uses it

```bash
# One command — stages nothing extra, output layout identical to a video build:
python scripts/start.py ./my-remotion-project --output ./my-splash --polish polished
```

`start.py` detects a Remotion project directory (package.json with a
`remotion` dependency), renders `SplashDesktop` and `SplashMobile` at the
polish tier's frame count, renders a designed poster frame (~35% progress by
default; override with `--poster-frame`), converts everything to WebP, and
writes the sequence manifest.

To start from this template: copy this directory, `npm install` inside it,
then customize `src/scenes/Splash.tsx` (open `npm run studio` to preview).

## Design rules for scrub scenes

Scroll-scrubbed sequences are **not** intro/outro videos — the user drags the
playhead in both directions. Author scenes accordingly:

1. Derive everything from `progress = frame / (durationInFrames - 1)`.
   Never use absolute frame numbers; every polish tier (90–360 frames) must
   span the same complete motion.
2. Continuous evolution, not entrances/exits — motion must look intentional
   paused at ANY point and scrubbed backwards.
3. No linear interpolation. Use the easings in `src/theme.ts`.
4. Move 2–3 properties together (translate + scale + opacity); layers drift
   at different rates for depth; idle elements breathe (sin-wave micro-motion).
5. Keep the five-layer stack: background mesh → mid glows/assets → foreground
   shape → color grade → grain + vignette. Never a flat solid background.
6. One theme object (`src/theme.ts`) — no inline colors or easings in scenes.
7. Keep renders deterministic: fixed seeds, no `Math.random()`, no `Date`.
8. Leave the lower third relatively calm — the real-DOM headline, copy, and
   CTA overlay there in the splash templates.

## Licensing note

Remotion is source-available, **not** MIT: free for individuals and small
teams (≤3 people), a paid company license above that — see
[remotion.dev/license](https://www.remotion.dev/license). This generator is
optional; the video pipeline (`start.py video.mp4`) has no such dependency.
