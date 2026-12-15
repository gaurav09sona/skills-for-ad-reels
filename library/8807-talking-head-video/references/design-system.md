# Design system & graphic archetypes

The shared look lives in `assets/remotion/src/theme.tsx`. Import from it so every
graphic is visually consistent. Below is what's in it and how to use it.

## Canvas
- **1080 × 1920, 30fps** vertical. All coordinates assume this.

## Palette (theme.tsx `T`)
Dark "premium / scientific / optimistic" scheme. One dark base, vivid accents.
- `bg0 #0A1018`, `bg1 #0F1A24` — backgrounds (radial gradient via `Backdrop`)
- `text #F4F8FC`, `textMute #9FB2C4`, `textDim #647689`
- `growth #22D3A8` (emerald-teal = 增长/正能量, also the default avatar ring)
- `amber #FBBF24`, `red #F0463C`, `blue #5AA9FF` — accents per topic
- `card #10202C`, `cardBorder #21384A`
Pick ONE accent to lead each graphic (tie it to the topic), reuse `growth` as the
through-line. Don't give every element equal color weight.

## Geometry that MUST be respected
- **Avatar safe zone** — `AVATAR_SAFE = {x:40, y:120, size:320}`. The circular
  avatar (300px) is composited top-left by ffmpeg. Keep titles/kickers/content
  out of this box. Put the kicker to its right: `x = AVATAR_SAFE.x + size + 28`.
- **Subtitle band** — bottom ~360px (y≈1540→1900) is reserved for burned
  subtitles. Keep ALL graphic content above y≈1540. Payoff callouts go at
  `bottom: 380–430`, never `bottom: 150`.
- Title block typically starts ~y460 (below the avatar zone), full width.

## Shared building blocks (theme.tsx)
- `Backdrop` — full-frame gradient + faint grid + topic-tinted glow. Wrap content.
- `Kicker` — small pill label (topic/source). Place right of avatar zone.
- `Title` — big bold entrance title; `size` prop, springs in.
- `useEnter(delay)` + `fadeUp(s, dist)` — staggered entrances. Stagger card/row
  reveals so the eye lands one item at a time.
- `useClipFade()` — wrap the OUTER `AbsoluteFill` opacity with this. It fades the
  clip's first/last ~10 frames to transparent. Combined with ProRes-4444 render,
  this is what crossfades the graphic onto the talking head at window edges.
  Every composition's root must use it.

## Render for alpha
Compositions must render `--codec=prores --prores-profile=4444`. The outer
`AbsoluteFill` opacity (from `useClipFade`) becomes real alpha, so edges are
transparent and the ffmpeg overlay crossfades. Opaque mp4 would cut to black.

## Graphic archetypes (copy the closest, then rewrite content)

Each is a real component in `assets/remotion/src/`. Match the narration shape to
the archetype, copy the file, rename, rewrite text, register in `Root.tsx`.

| Archetype | File | Use when the narration is… | Key slots |
|---|---|---|---|
| **Image + callout** | `RecruitChart.tsx` | "look at this chart/screenshot" — a supplied image you annotate | image on a white card + animated glow line tracing the key trend + badge callout + two contrast pills |
| **Data cards** | `MedicalCards.tsx` | a list of 2–4 items each with a punchy metric (X%, ↓N, 0→1) | stacked cards: tag · name · big metric · sub; staggered entrance |
| **Two-column compare** | `WetDry.tsx` | "before vs after", "traditional vs AI", funnel reduction | left vs right columns, arrow between, optional funnel/number readout |
| **Flow / system** | `PromptToDrug.tsx` | a process or architecture — controller → parts → loop | central node → 3 agent/step nodes → closed-loop banner |
| **Big number** | `Edison.tsx` | one dramatic comparison ("4-6 months → 16 hours") | struck-through old value → giant new value → bridging punchline |
| **Key list** | `ThesisKeys.tsx` | a thesis + 2–4 supporting points | title + struck phrase + icon rows + footnote |

### Archetype tips
- **Image + callout**: you can't perfectly trace a line in a static image — overlay
  a stylized glow path + pulsing dot near the key endpoint; it reads as intentional.
- **Big number**: this archetype can read as "AI replaces humans". If that's not
  the message, add a bridging line (augment-not-replace, → new value) that tees up
  what the speaker says next.
- Keep numbers/metrics as the hero — large, accent-colored, with a soft glow
  (`textShadow: 0 0 40px <accent>66`).

## Durations
`durationInFrames = round(windowSeconds * 30)`, where the window comes from the
segment map. The clip length should equal its window so the overlay fills it and
the end-fade lands on the boundary.
