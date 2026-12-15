# Pro vs AI — blind test protocol

Run this **before shipping** any launch, trailer, or gallery film. The user standard:

> Show a human two films. They should guess ours is the professional one.

## Test setup

1. Export your film and one reference from `pro-launch-corpus.md` (same category).
2. Or: export your film and a known AI template launch (generic SaaS promo).
3. Watch on phone, muted first, then with sound.
4. Score honestly — no passing with "good enough."

## 12-point blind test

Score each 1 (AI tell) or 0 (pro). **Any 2+ failures = not shippable.**

| # | Question | AI if yes |
|---|----------|-----------|
| 1 | Could the hero copy belong to any startup? | Generic category language |
| 2 | Same entrance animation on 3+ elements? | Uniform fade-up / spring |
| 3 | Centered type stack in 3+ beats? | Template layout |
| 4 | UI looks invented, not from the real site? | Fake dashboard |
| 5 | Cuts feel arbitrary, not musical? | Off-beat edits |
| 6 | Every scene same length ±10%? | Mechanical pacing |
| 7 | No cursor, typing, loading, or scroll? | Static mockups |
| 8 | Transitions all same style? | All fade or all wipe |
| 9 | Music could be removed without changing edit? | Visual not sound-led |
| 10 | First frame could be any brand? | No ownable open |
| 11 | Final frame weak or generic logo only? | No resolution |
| 12 | Scrub 10 random frames — any "template" frame? | AI composition tell |

**Pass:** 0–1 failures. **Revise:** 2–3. **Rebuild:** 4+.

## Side-by-side comparison method

```md
| Dimension | Reference (pro) | Ours | Gap |
|-----------|-----------------|------|-----|
| Open frame | | | |
| Cut rhythm | | | |
| Type treatment | | | |
| UI fidelity | | | |
| Motion variety | | | |
| Sound sync | | | |
| End frame | | | |
```

Fix the **largest gap** first. Re-run test.

## What pros do that AI skips

1. **Site audit** — visit the live product URL; screenshot nav, hero, CTA.
2. **Steal sheet** — 2 corpus entries analyzed into concrete dials.
3. **Beat map** — mark downbeats on the score before layout.
4. **Human stagger** — offset table per scene, not `i * 5`.
5. **Interaction beats** — hover → click → load → reveal.
6. **Imperfect durations** — 47f not 45f where it feels better.
7. **Critique with eyes closed** — if edit feels wrong blind, fix sound/cuts.

## Mandatory in creative brief

```md
Corpus refs studied: [linear, stripe, ...]
Steal sheet complete: yes/no
Blind test score: __/12
Top 3 fixes from test: ...
```

## Skill enforcement

Listed as ship blocker in `SKILL.md`:
- Blind test not run
- Score > 1 failure
- No corpus refs cited in brief
