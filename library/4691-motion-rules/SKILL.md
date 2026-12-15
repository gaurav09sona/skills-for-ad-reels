---
name: motion-rules
description: Use whenever you animate anything, including UI transitions, page and scroll effects, motion graphics, product demos, and video compositions (HyperFrames, Remotion, GSAP, CSS, Framer Motion, After Effects expressions). Gives the timing, easing, choreography and sound rules that make motion feel smooth and expensive instead of robotic. Apply it before writing animation code, and run its checklist before you call the work done.
---

# Motion rules

Motion feels cheap for three reasons: things move at constant speed, things pop into existence, and things move in silence. Fix those three and most of the "AI-made" look goes away. The other nine rules are refinements.

Before you write animation code, decide for each moving element: what it does (enter, move, exit, emphasise), how far it travels, its easing, its duration, and when it starts relative to its neighbours. Say these out loud in your plan.

## 1. Start fast, then slow down

Real objects that arrive lose speed as they settle. Use ease-out for anything entering or arriving, ease-in for anything leaving, and ease-in-out for things that move from one resting place to another.

- Default entrance: `power3.out` or `expo.out` (GSAP), `cubic-bezier(0.16, 1, 0.3, 1)` (CSS).
- Default exit: `power2.in`, about 60 to 70% of the entrance duration.
- Linear only for constant physical motion (a conveyor, a spinning wheel, a ticking clock hand).
- Slow motion is exponential, not linear: the remaining distance shrinks by the same fraction each second, so it never feels like it stops.

```js
// frames left (or distance left) decaying toward zero: fast at first, then slower and slower
const left = (t) => start * Math.exp(-t / tau); // tau = how slow it gets; 2 to 4 s reads as bullet time
```

## 2. Nothing just appears

Every element enters with at least two properties changing together: opacity plus a small move (y 20 to 60 px, or scale 0.96 to 1, or a blur that clears). Every element also leaves; it never vanishes on a cut unless the whole scene cuts.

```js
tl.fromTo(card, { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.5, ease: "expo.out" }, t);
```

Small travel distances look premium. Big travel distances look like a slideshow.

## 3. Every move makes a sound (video)

Sound is half of what people call "smooth".

- One soft whoosh per big move or new scene: about 6 to 10 in a 30 second video. More than that turns into noise.
- Anything that counts gets a tick per step, and the ticks follow the motion: fast and high while it's fast, sparse and lower as it slows.
- A low drone under a tense stretch, swelling toward the payoff.
- Silence before the big moment: drop music and drone 0.2 to 0.3 s before the hit, so the hit lands out of silence.
- No clicks, pops or UI blips on every element. Sound the moves that matter.

For UI, sound is optional and should be rare (a send, a success). Most apps should stay silent.

## 4. Duration follows distance and size

| What moves | Duration |
|---|---|
| Hover, press, small toggle | 120 to 200 ms |
| UI element enters or exits | 250 to 450 ms |
| A panel, card or modal | 400 to 600 ms |
| A scene change or camera move in video | 500 to 1000 ms |
| A slow camera push across a shot | the whole shot |

Bigger and farther means longer. Exits are shorter than entrances.

## 5. One focal point at a time

The eye can follow one moving thing. When several things enter, stagger them 60 to 120 ms apart in reading order, and keep everything else still. If two things must move at once, make one of them the hero (bigger move) and the other a support (smaller, slower).

## 6. Overlap, don't queue

The next motion starts before the previous one finishes, usually 0.1 to 0.2 s early. Queued animations (wait, move, wait, move) feel like a loading screen.

```js
tl.to(a, { y: 0, duration: 0.5 }).to(b, { y: 0, duration: 0.5 }, "-=0.2");
```

## 7. The camera always breathes (video)

A frame that holds perfectly still for more than about 3 seconds looks like a screenshot. Give every shot a slow push (scale 1.0 to 1.1 across the shot, `sine.inOut`), and put a quick push or punch (scale up 4 to 8% in 0.1 s, then settle) on the beat that matters. Change framing every 5 to 10 seconds: wide, close, macro, wide.

## 8. Anticipate the big moment

Before a big move: a short hold, a tiny counter-move, or a slow build (rising drone, slowing ticks, a counter running down). The longer the viewer waits for something they can see coming, the harder it is to look away. Then release it fast.

## 9. Heavy things don't bounce

Overshoot (`back.out(1.4)` to `back.out(1.8)`) is for small, light, playful things: icons, badges, chips. Cards, panels, products and anything "heavy" settle without overshoot (`expo.out`). Never bounce text people need to read.

## 10. Debris obeys physics

Shards, particles and confetti: launch fast with `power3.out` horizontally, rise with `power2.out`, then fall with `power2.in` (gravity), spin as they go, and fade only at the end. Use a seeded random generator so every render throws the same pieces.

## 11. Drive everything from time

Compute numbers, counters, positions and progress from the current time, never from the previous frame's state. Then any frame can be rendered, scrubbed or seeked on its own (required for HyperFrames, Remotion and any frame-by-frame renderer), and nothing drifts.

```js
const draw = (t) => { counter.textContent = Math.ceil(left(t)); bullet.style.left = x0 + dist(t) + "px"; };
tl.fromTo(clock, { t: 0 }, { t: T, duration: T, ease: "none", onUpdate: () => draw(clock.t) }, 0);
```

## 12. Small details add up

The difference between "made by a template" and "made by a studio" is usually five quiet details: a soft contact shadow under objects, a faint motion trail, a light vignette or glow, a thin frame element (viewfinder corners, a timecode, a device outline), and type that is lighter and smaller than you first think. Add them, then remove anything that competes with the focal point.

For UI, always respect `prefers-reduced-motion`: keep opacity changes, drop the movement.

## Checklist before you ship

- [ ] Nothing moves at constant speed unless it is physically constant.
- [ ] Nothing pops in or out; every entrance changes opacity plus position, scale or blur.
- [ ] Exits are shorter than entrances.
- [ ] Only one focal point moves at a time; groups are staggered.
- [ ] No frame in a video holds still for more than about 3 s.
- [ ] Big moves have a sound; there are not more than about 10 whooshes per 30 s; there is silence before the big hit.
- [ ] Counters and progress are computed from time.
- [ ] Text is readable at phone size while it moves (and it stops moving before people need to read it).
