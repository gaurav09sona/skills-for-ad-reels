# Human craft — every video must look directed

Load with `the-best.md` and `showcase-worthy.md`. **No exceptions.**

AI motion is recognizable in 2 seconds. Human motion is **edited** — varied timing, weighted holds, micro-drift, hard cuts.

---

## The 2-second test

Scrub any frame. If it looks like a Canva template or ChatGPT video → fail.

| AI tell | Human fix |
|---------|-----------|
| Everything fades up 20px | Mask reveal, slide, cut, scale-from-origin — **vary by role** |
| Same spring on all elements | `HUMAN_SPRING` + different delays per element |
| Uniform 3-frame stagger | `humanStagger(i)` — offsets 0,2,5,7,10… |
| Static hold >48f, frozen | `humanDrift(frame, seed)` on hero type + UI |
| Purple mesh / glass cards | Flat brand bg — see `anti-slop.md` |
| Words-only beat | Add stat, UI, or video subject |

---

## Code — use on every film

```tsx
import {humanDrift, humanStagger, HUMAN_SPRING} from "../utils/humanMotion";

// Drift on holds
transform: `translateY(${humanDrift(frame, 2, 6)}px)`

// Stagger list items
const delay = humanStagger(i, 8);

// Springs
spring({ frame: frame - delay, fps, config: HUMAN_SPRING })
```

**Every zone** in `LaunchMotionWorld` and `ShowcaseProductWorld` should have drift on the primary subject after it lands.

---

## Timing weights (promo / launch)

| Element | In (frames) | Hold before next motion |
|---------|-------------|-------------------------|
| Hero stat / word | 12–18 | 24–40 with drift |
| Supporting line | 8–14 | 18–30 |
| UI panel state | 10–16 | interaction-driven |
| Chip / label | 6–10 | — |
| Cut to next beat | — | hard cut or zone snap |

**Variation rule:** stagger related items at 2, 5, 7, 10 frames — never exactly 3, 3, 3.

---

## Sound = human

- Music edited to beats — not wallpaper loop
- Arrangement shift at ~0:10 and ~0:22 on 30s films
- No metronomic hi-hat ticks
- Brief silence before lockup resolve (optional, 6–12f)

See `premium-sound.md` for mix craft.

---

## Polish stack (every composition)

```tsx
<FilmGrain opacity={0.018} />
<CinematicVignette />
<Audio src={staticFile("music.mp3")} volume={0.92} />
```

Product films need vignette + grain same as launch — not optional.

---

## Before ship — human checklist

- [ ] Scrubbed 10 random frames — any uniform fade-up spam?
- [ ] Primary subject drifts during holds?
- [ ] Stagger timings varied (not robotic)?
- [ ] Music present; cuts feel phrase-aligned?
- [ ] Would a motion designer guess this was **edited by hand**?

Load `human-animation.md` for deep craft. This file is the **ship gate**.
