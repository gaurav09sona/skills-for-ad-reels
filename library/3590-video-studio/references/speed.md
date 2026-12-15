# Speed, cost and token budget

Measured while building the example video (October 2026, Windows laptop, Intel i5, 16 GB, no NVIDIA GPU), plus research.

## What the example video cost
- About 6 full draft renders at 8.5–14 min each, final CRF 16 render ~15 min. Most fixes were
  found only after a full render.
- One Sonnet builder resumed 4 times grew to ~470k tokens. 3 expert review rounds (two different strong models each).
  7 research agents at ~85–180k tokens each. About 1 h lost to a music hunt before a reference
  song was asked for.

## The cheap fast loop (use this while building)
1. `npx --yes hyperframes@0.8.103 lint` and `check` (add `--at-transitions` if available) — seconds.
2. `npx --yes hyperframes@0.8.103 snapshot --at 3.9,7.7,12.5,...` — ~40 s for 4 frames. Grab
   frames at every scene change (+0.15 s) and every punchline. This catches double exposures,
   cut-off words and wrong numbers without a render.
3. Full render only when the stills are clean, and at most once per review round.
4. Measured: `--workers 4` ~33 % faster than 1 worker; `--gpu` saves only seconds.
5. Close other apps first: with <1 GB RAM free, the same draft took 5m50 to 12 min.

## Make the next project faster to render (proposed, not yet tested on our layout)
- Build each scene as its own sub-composition file so one scene renders alone
  (`render -c compositions/NN.html`); HyperFrames has no time-range flag.
- Avoid `mix-blend-mode` and `filter: drop-shadow` where possible: they force the slow screenshot
  capture mode. The example never used the fast mode. Possibly ~2× faster renders.

## Tokens and models
- Fresh, bounded builder agents (one per phase, ~90k each) beat one agent resumed many times:
  the resumed context keeps growing and is re-read each turn. Subagent cache lasts ~5 minutes.
- Mechanical steps (render, contact sheet, ffprobe, loudness printout) → Haiku. Scene building →
  Sonnet. Hard bug or a piece Sonnet got wrong twice → Opus. Plan review and finished-render
  review → two strong models asked independently (e.g. Claude Fable and a GPT model), at most 2 rounds per video.
- Review from snapshots and contact sheets, not by having agents re-read big files.
- Ask the owner for a reference song on day one (see `sound.md`).

## Budget for video #2 (estimate, following the above)
Roughly 1–2 hours of work and ~0.85M tokens, against ~4 hours and ~1.4M+ for the first one.
