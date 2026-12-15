---
name: kinetic-type
description: Use for text-only or typography-heavy videos in this repo. The reusable effects in src/textpromo (slam, rise, decode, glitch, letter drop, marquee, slot digits, scene transitions) and how to cut on the beat.
---

# Kinetic type toolkit

Components live in `src/textpromo/fx.tsx`; `src/TextPromo.tsx` shows each one in use.

| Component | Use for |
| --- | --- |
| `Slam` | Headline words hitting the screen |
| `Rise` | List items revealed through a mask |
| `Decode` | Brand or tech names |
| `Glitch` | Problems, warnings |
| `Drop` | A warm, playful sentence |
| `Marquee` | Long lists as background texture |
| `Slot` | Prices and big numbers |
| `Scene` | Wrapper with transitions: circle, bars, up, left, split, zoom, diag |

## Rules
- Time everything in beats with `B(n)` from `timing.ts` (128 BPM for avicci.mp3). For another track, change the BPM there.
- Put sounds in `cues.ts`, not inline. Impacts listed there also drive camera shake.
- Size headlines with `fit(text, maxWidth)` so they never overflow.
- Keep key text between y=200 and y=1700.
