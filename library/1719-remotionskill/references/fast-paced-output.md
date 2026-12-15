# Fast-Paced Human Output Reference

Load this reference for every launch video, trailer, promo, or reel. **Slow, silent, sparse, or
off-brand output is a failure** — not a stylistic choice.

## The target look

Think: premium product launch cut by a human editor — fast rhythm, confident transitions, music that
drives the cut, motion that feels **weighted and intentional**, brand colors and type from the
project's own system.

Not: slideshow fade-ups, one centered line per scene, no music, 4-second holds, purple gradients.

**Fast does not mean waiting on one slide.** A common failure mode: one headline fades up, sits for
3 seconds, fades to the next headline, sits again. That is a PowerPoint deck, not a film.

The target is **trailer editing** — lots of emphasis hits, layered motion inside each beat, hard cuts
on the music, something new every 0.5–1.5 seconds. The viewer should feel momentum, not patience.

## Anti-slideshow rule — the #1 pacing failure

**USE MUSIC.** Step 4 in the revision loop is non-negotiable: if the render has no music bed, stop
and add score before more motion work. Map beats to a BPM grid; cuts land on downbeats.

```txt
BAD:  Scene 1 → one line fades up → hold 90 frames → fade to Scene 2 → one line → hold 90 frames
GOOD: Hook slams (12f) → supporting word hits (8f stagger) → UI wipes in (10f) → hard cut →
      stat punches (6f) → logo resolve (15f) → next beat before the music bar ends
```

**Never let one composition sit static** while waiting for the viewer to "read" everything. In fast
promos:

- Max **36 frames (1.2s @ 30fps)** on a single static composition before a cut, transition, or new emphasis hit.
- Target **1.5–3 visual events per second** across the full piece.
- Each "scene" should contain **2–5 internal emphasis moments** — not one entrance then silence.

### What counts as a visual event

Each of these is one event toward density:

- Hard cut to new layout
- Headline word or phrase slam (kinetic emphasis)
- UI panel / screenshot / card entering
- Scale pop or mask reveal on an existing element
- TransitionSeries transition (counts as event at midpoint)
- Stat, label, or chip snapping in
- Background or grade shift
- Camera push or shared-element transform
- Designed SFX accent on a hit (not per-letter beeps)

An 18s promo should have **25–40+ events**, not 8 fade-ups.

### Emphasis hits — stack them

Think **ems** as in editorial emphasis: punctuation on the timeline.

```md
| Frames | Event |
|---|---|
| 0–12   | Hook word 1 slams from left |
| 12–20  | Hook word 2 + underline draw |
| 20–28  | Subline snaps in, smaller |
| 28–32  | Hard cut — background swap |
| 32–45  | UI frame scales in + chrome details stagger 2f apart |
| 45–50  | Feature label pops |
| 50–55  | Hard cut to next beat |
```

Within one beat sheet row you can have **multiple rows of micro-timing**. Do not collapse a beat into
"a scene component that fades up one `<h1>`."

## Ship blockers — do not deliver

If **any** of these are true, the video is not done:

| Blocker | Fix |
|---|---|
| No music in final render | Add scored bed; edit to beats |
| Fewer than 6 scene changes in 15s+ promo | Add beats; shorten scenes |
| Any static composition held > 36 frames without new hit | Add emphasis hit or cut sooner |
| Fewer than 20 visual events in 18s promo | Stack intra-scene ems; split beats |
| Average scene > 1.5s without 2+ internal events | Decompose into micro-beats |
| Only one animation per scene then hold | Layer 3–5 emphasis hits per beat |
| Average scene > 2.5s without narrative reason | Cut faster; use hard cuts |
| Only opacity fades between scenes | Add TransitionSeries: slide, wipe, clockWipe, iris |
| Brand colors/fonts ignore codebase tokens | Re-read `brand/BRAND.md`, tokens, CSS vars |
| First competent render shipped | Run minimum 3 critique passes |
| One element fading up per scene, center frame | Layer composition; asymmetric layout |
| Same layout archetype 3+ times in one video | Assign Layout Palette; change composition shape |
| New video copies prior project's layout order | Change open, UI frame, metric shape, and end treatment |
| `@remotion/transitions` missing on multi-scene work | Install and wire TransitionSeries |
| Transitions longer than 20 frames on fast-cut piece | Trim to 6–15 frames |
| SFX beeps on every text entrance | Replace with 4–6 designed palette sounds at peaks only |

## Default dials — launch / trailer / promo

When the user asks for a launch film, trailer, or promo and does not specify pacing:

```md
Creative Read: Fast trailer cut — stacked emphasis hits, never wait on one slide, cut on music.

PACING:     FAST     — 0.4–1.2s per beat; max 36f static; 1.5–3 events/sec
MOTION:     EDITORIAL — hard cuts, slams, wipes, staggered ems; one fade-up per scene = fail
DENSITY:    HIGH     — 3–5 emphasis hits inside each beat; layered type + UI + detail
MUSIC:      REQUIRED — cut on downbeats; ems land on percussive hits
TRANSITIONS: MIXED    — TransitionSeries 6–12f; hard cuts preferred over slow fades
BRAND:      CODEBASE — adopt tokens before inventing; read brand/BRAND.md if present
```

## Scene count minimums

For fast promos, **scene count alone is not enough** — count visual events (see above).

| Duration | Min beats | Min visual events | Max avg beat length |
|---|---|---|---|
| 10–12s | 8 | 15 | 1.0s |
| 15–18s | 10 | 25 | 1.2s |
| 20–30s | 14 | 35 | 1.5s |
| 30–60s | 20 | 50 | 2.0s |

A "scene" is a distinct visual beat — new composition, hard cut, or full-screen transition.

## TransitionSeries — mandatory pattern

For multi-scene Remotion work, use `@remotion/transitions`:

```tsx
import { TransitionSeries, linearTiming } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { slide } from "@remotion/transitions/slide";
import { wipe } from "@remotion/transitions/wipe";

// Mix transition types — do not use only fade()
<TransitionSeries>
  <TransitionSeries.Sequence durationInFrames={45}>
    <SceneHook />
  </TransitionSeries.Sequence>
  <TransitionSeries.Transition
    presentation={slide({ direction: "from-right" })}
    timing={linearTiming({ durationInFrames: 10 })}
  />
  <TransitionSeries.Sequence durationInFrames={60}>
    <SceneReveal />
  </TransitionSeries.Sequence>
  {/* ... */}
</TransitionSeries>
```

**Rules**

- Transition duration: **6–15 frames** for fast-cut promos; 15–20 only for cinematic brand films.
- Rotate presentations: slide, wipe, fade, clockWipe — not the same one every time.
- Match transition direction to narrative (slide = progress, wipe = reveal, cut = punch).
- Hard cut (0-frame transition) is valid and often best — use intentionally.

## Music — non-negotiable for promos

1. Write sonic brief before selecting track.
2. Music must exist in `public/` or project assets — **silent promos fail pre-flight**.
3. Map beat sheet columns to musical phrases (downbeats, drops, breaks).
4. Cut scenes on bar boundaries where possible.
5. Prefer tracks with intro → build → resolve; edit length to video duration.
6. If no licensed track: generate or compose a simple percussive bed — still must have rhythm and structure.

Eyes-closed test: listener should feel pace and energy without visuals.

## Human motion on fast cuts

Fast does not mean sloppy. Fast **human** work still has craft — but **short holds, many hits**:

- **Emphasis slams** — headline words hit on 6–12 frames, not 30-frame fade-ups
- **Stagger bursts** — chips, labels, UI details enter 2–3 frames apart, not one-by-one slowly
- **Hard cut punctuation** — background swap or layout jump between emphasis groups
- **Split property timing** — opacity finishes before position settles
- **Micro-holds only** — 8–24 frames after a hit, then next event (not 60–90 frame reads)
- **Cut on the music** — visual hits align to kick, snare, or phrase change

Avoid: one element fading up per scene then waiting. That is the slideshow tell.

### Remotion pattern — stacked ems in one sequence

Do not build `Scene.tsx` as a single fade-up. Build a **timeline of hits**:

```tsx
const HIT = 8;  // frames between emphasis moments

// Beat: 45 frames total, 4 internal events — not one 45-frame fade
const word1 = interpolate(frame, [0, 10], [0, 1], { extrapolateRight: "clamp" });
const word2 = interpolate(frame, [HIT, HIT + 10], [0, 1], { extrapolateRight: "clamp" });
const uiIn = interpolate(frame, [HIT * 2, HIT * 2 + 12], [0, 1], { extrapolateRight: "clamp" });
const cutBg = frame >= HIT * 3 ? 1 : 0; // hard swap at frame 24
```

Use `<Sequence from={...} durationInFrames={...}>` for sub-beats inside a scene when cleaner.

## On-brand execution

Before scene 1:

1. Read `brand/BRAND.md` if it exists.
2. Map `colors`, `fonts`, `radius`, button styles into Remotion tokens file.
3. Use project logo/mark from `brand/logo.svg` or discovered assets.
4. Copy voice from brand doc — short, product-native sentences.
5. If marketing site exists in repo, match its flat precision / aesthetic.

**Flat Precision brand** (when this repo's brand applies):

```txt
bg #000000, surface #0A0A0A, text #FAFAFA, secondary #A1A1AA
Inter + JetBrains Mono, white pill CTAs, no gold/vermillion/gradients
```

## Pre-flight checklist (fast-paced)

```md
[ ] Music bed present and edited to story
[ ] 10+ beats in 15s+ video; 25+ visual events in 18s
[ ] No static composition > 36 frames without a new hit
[ ] Each beat has 2+ internal emphasis moments (not one fade-up)
[ ] TransitionSeries or motivated hard cuts between beats
[ ] Hook visible by frame 12; second hit by frame 24
[ ] Brand tokens in code match discovery doc
[ ] No uniform fade-up spam (AI tell checklist passed)
[ ] Preview rendered and watched with sound + muted
[ ] Final frame is conclusive — not a template tail
```

## Revision loop for "not good enough"

When output feels weak or "waits on slides":

1. **Add emphasis hits** — split each slow scene into 3–5 micro-events on the timeline.
2. **Halve hold times** — if nothing new happens for 1s, something is wrong.
3. **Double event count** — count visual events; below 25 in 18s → add more.
4. **Add music** — if missing, stop and add before more motion work.
5. **Replace fades with slams/cuts** — kinetic type, hard cuts, wipes.
6. **Layer each beat** — background swap + type hit + UI/detail minimum per beat.
7. **Re-read brand tokens** — fix any off-palette color.
8. Re-render preview. Do not ship until blockers clear.
