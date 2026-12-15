# Craft rules (settled while building the example video)

Sources: two independent AI expert reviews of the example video, plus research on how top teams make launch videos. "Observed" = we saw
it in our own renders.

## Readability (observed)
- On a phone, a 1920-wide video is ~400 px wide (scale 0.21). Text that carries meaning needs
  **≥58 px** on the 1920 canvas (big words 90–200 px). Smaller text is texture only.
- In square 1080×1080 the scale is better (~0.37), so ≥40 px there.
- Reading speed: ≤13 characters per second; a big-word line must be fully on screen ≥1.5 s.
- Counters land early and hold ≥1 s. A frame caught mid-count shows a fake number.
- Most viewers watch muted: the big words must tell the whole story without sound.

## Motion
- Entrances ease out (`expo.out`, `power3.out` or `cubic-bezier(0.23,1,0.32,1)`); avoid ease-in
  entrances. Overshoot 5–8 % at most. Never scale in from 0 (start ~0.85–0.9).
- Letter staggers 30–80 ms. Linear is fine for typing and counters.
- Whip / push transitions: entering and leaving scenes use the **same** easing, or two transparent
  scenes double-expose for ~0.25 s (observed in the example).
- Something always drifts slightly (camera 1.00 → 1.06 per scene), but give punchlines a still hold.
- Motion blur only on 2–3 slams. Grain 4–6 % opacity, once, over everything.
- "Zoom to the click": move the scene camera toward the button (transformOrigin at the button,
  ~1.15–1.2) during the press; cursor arrives on a curved path (x `power2.inOut`, y `power3.out`)
  just before the click, small ripple on click.
- Cards / UI introduced once stay put; don't hide and re-slam them (reads as a stutter).
- Everything is driven by the GSAP timeline: no `setTimeout`, seeded randomness only, so any frame
  renders on its own when the renderer seeks.

## Structure
- Hook in the first 1–2 s; frame 0 is the thumbnail, design it as a still.
- Hard cuts on bar lines in the energetic half; a deliberate silence before the drop is the
  strongest beat (example: 19.5–20.0 s).
- One job per video; end on an invitation plus the site, on screen ≥2 s.
- Second half calls back to the first half's objects (tabs fold into agent cards, the bad email is
  rewritten live): before/after on the same things lands better than new title cards.

## Layout for other shapes
- Square / 4:5 are re-layouts, not crops: drive layout from one aspect setting; headlines may wrap
  (explicit line breaks), cards go 2×2, windows stack. Use `--u` units, never raw pixels.
