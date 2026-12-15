# Human Animation Reference

The difference between a $200 template and a $10,000 motion piece is not more effects. It is
**human judgment** visible in timing, restraint, variation, and edit logic. AI-generated motion
graphics are recognizable because everything moves the same way, at the same speed, with the same
easing, to the same beat. Human work feels **edited**, **weighted**, and **specific**.

Load this reference before Pass 5 (Motion) and during every critique pass.

## The AI look — recognize and eliminate

If two or more of these are true, the work reads as AI-generated. Fix before shipping.

| AI tell | Human alternative |
|---|---|
| Every element fades up + 20px | Varied entry patterns per meaning (mask, slide, cut, scale-from-origin) |
| Identical spring on all objects | One easing family; different durations and curves per role |
| Same 15-frame duration everywhere | Duration scales with visual weight and narrative importance |
| Bounce on text and cards | Bounce reserved for one playful moment or never |
| Purple/blue gradient mesh background | Brand color field, photography, paper, or one intentional gradient |
| Floating glass cards with blur | Real UI, editorial type, or one solid structural surface |
| Particle fields and sparkles | One motivated texture or none |
| Swoosh on every transition | Hard cut, match cut, or shared-element transform |
| Everything centered | Asymmetric grid with optical balance |
| Word-by-word kinetic type | Phrase-based typography with holds |
| Camera always zooming | Static frames with one motivated camera move |
| Motion never stops | Deliberate holds; 30–90 frame settles *(exception: fast promos — see below)* |
| Charts animating decoratively | Data geometry tells the insight |
| Stock icon + emoji | Brand icons, real UI, custom vectors |

## Human timing principles

### Weight hierarchy

Heavier elements move slower and settle longer. Light elements can snap.

```txt
Hero headline     18–30 frames in, 45–75 frames hold
Supporting line   10–18 frames in, 30–50 frames hold
UI panel          12–20 frames in, realistic interaction timing
Label / chip      6–10 frames in, fast but not instant
Micro detail      4–8 frames, or static
```

Do not give a 12-frame entrance to everything.

### Intentional variation

Human editors vary timing by **2–4 frames** between similar elements. Perfect mathematical
uniformity feels synthetic.

- Stagger related items 2, 3, 4, 3, 2 frames — not exactly 3 every time.
- Let the primary element arrive 2 frames before its supporting group.
- End the hero hold 5 frames longer than supporting copy.

Variation must stay subtle. Chaos is not humanity.

## Fast promo override — when user wants fast / trailer / launch cuts

For launch videos, trailers, promos, and reels, **ignore long-hold guidance above**. The failure
mode is waiting on one slide.

```txt
Fast promo holds:
  Emphasis hit (word slam, stat pop)   8–18 frames hold, then next hit
  Full beat (one idea group)           max 36 frames before cut or new em
  Hero headline (entire phrase)        max 24 frames static — then move
  Between major beats                  hard cut or 6–12f transition
```

**Stack emphasis hits** inside each beat — 3–5 events per beat sheet row. Use `references/fast-paced-output.md`.

| Slow (wrong for promos) | Fast (correct) |
|---|---|
| One H1 fades up, holds 3s | Word 1 slams, word 2 hits, subline snaps, cut |
| Scene = one React component, one entrance | Scene = timeline of `<Sequence>` sub-hits |
| Viewer finishes reading then next scene | Next hit before they finish reading |
| 8 scenes × 2s each | 10 beats × 4 ems each = 40 moments |

Load `references/fast-paced-output.md` before Pass 5 on any fast-paced request.

### Split property timing

Never animate opacity, position, scale, and blur on one identical curve.

Human pattern:

```txt
Opacity   ████████░░░░░░░░  (finishes first)
Y pos     ░░████████████░░  (main movement)
Scale     ░░░░██████████░░  (settles last)
Blur      ████░░░░░░░░░░░░  (clears early)
```

This creates dimensionality that reads as crafted, not templated.

### Holds are the luxury signal

Cheap motion never stops. Expensive motion **rests**.

- After a hero line lands, hold 30–90 frames before the next major event.
- Let the viewer read. Let the music breathe.
- Micro-motion during a hold (1–2px drift, subtle grain pulse) is acceptable; new entrances are not.

## Easing like a human

### Default to editorial curves, not bouncy springs

For most product and brand work:

```ts
// Precise editorial — use for type, UI, cards
const editorial = Easing.bezier(0.22, 1, 0.36, 1);

// Confident entrance — hero moments
const confident = Easing.bezier(0.16, 1, 0.3, 1);

// Exit acceleration — elements leaving frame
const exit = Easing.bezier(0.4, 0, 1, 1);

// Cinematic camera only
const camera = Easing.bezier(0.45, 0.05, 0.55, 0.95);
```

Springs are for UI that should feel physically interactive — a toggle, a drag, a bounce on one
playful beat. Not for every text block.

### Overshoot rule

Maximum one overshoot moment per 15 seconds. Usually zero.

## Choreography that feels directed

### Enter by narrative role, not layer order

Wrong: background → border → shadow → text → icon (layer stack order)
Right: stage → primary message → proof → detail

### Group waves, not item parade

Wrong: 12 list items enter one-by-one over 36 frames
Right: 3 groups of 4, each group enters as a unit with 4-frame internal stagger

### Cut like an editor

Hard cuts are human. They signal confidence. Use them when:

- the idea changes;
- the energy should jump;
- a match cut is available;
- the music hits a downbeat.

Do not tween across every idea change.

### Shared-element continuity

The hallmark of studio work: an element from scene A becomes scene B.

Plan these in the beat sheet. Examples:

- word scales into a UI label;
- dot becomes chart vertex;
- crop rect expands to full product frame;
- line becomes timeline axis.

## Typography motion — human, not template

- Animate **phrases**, not streams.
- Manual line breaks only.
- Primary word may scale 3–5%; supporting words stay stable.
- Tracking opens or closes on one word max per scene.
- No per-letter random offsets.
- No wave, glitch, or scatter effects unless the concept is explicitly experimental.

## Product UI motion — feel real

Human product films mimic **actual interaction timing**:

- cursor moves with slight acceleration, not linear teleport;
- click → 3–6 frame delay → response;
- loading states are honest duration, not instant;
- scroll has inertia feel;
- typing appears at human speed when shown.

Fake "demo theater" with instant everything reads as AI.

## Camera as human operator

One motivated camera move per 10–15 seconds is often enough.

- Push in when intimacy or importance increases.
- Pull out when context is revealed.
- Pan to follow a single workflow.
- Never orbit just because 3D is available.

Add **imperceptible drift** (0.5–1px per frame) only on cinematic brand work — never on UI demos.

## Micro-imperfection (advanced)

Studio work is clean, not sterile. Subtle human signals:

- optical alignment over mathematical centering;
- 1-frame early cut on a musical accent (feels edited, not generated);
- slight opacity difference between duplicate elements (0.92 vs 1.0);
- one element 2px off-grid to create tension, resolved later;
- texture grain that breathes at 1–2% opacity shift.

Do not add sloppiness. Add **judgment**.

## Frame-by-frame audit

Scrub the timeline. On any random frame ask:

1. Is only one thing moving?
2. Is something holding still with confidence?
3. Would a motion designer have chosen this easing?
4. Does this frame look composed, not generated?
5. If I screenshot this, would it work as a poster frame?

If any answer is no, revise.

## Revision priority for AI-looking work

1. Remove 50% of motion — keep the essential.
2. Replace all identical entrances with 2–3 chosen patterns.
3. Add holds after every major beat.
4. Replace springs with editorial beziers on type.
5. Cut one transition to a hard cut.
6. Kill particles, orbs, and glass cards.
7. Re-time to music phrases, not frame count habit.
