# Director Playbook Reference

The operational manual for running a full creative-director session. Follow in order. Do not skip
gates.

## Session phases

### Phase 0 — Intake (mandatory)

Deliverables:

- codebase brand audit summary;
- objective, audience, platform, duration;
- list of available assets and gaps;
- decision: adopt codebase theme or user override.

**Gate:** Do not proceed without stating brand source.

### Phase 1 — Concept (mandatory)

Deliverables:

- 3 internal concepts, 1 selected;
- one-sentence story;
- emotional arc table (see `emotional-arc.md`);
- creative brief;
- **corpus steal sheet** — 2+ refs from `pro-launch-corpus.md` (template: `corpus/steal-sheet-template.md`); include `motion-so` for launch work; `y-combinator` for accelerator/institution;
- **cracked bundle started** — `launch-brief-template.md` + `storyboard.json` for customer-facing launches;
- reference principles (not copies).

**Gate:** Can you explain why this concept is stronger than the other two? Steal sheet started?

### Phase 2 — Blueprint (mandatory)

Deliverables:

- beat sheet with time, visual, copy, motion, audio columns;
- **Motion pipeline gates** — Research + Plan complete before build (load `references/motion-pipeline.md`);
- **4-beat storyboard** for launch films: Cold Open → Hook → Product Reveal → Logo Lockup;
- **Layout Palette** — named archetype per beat (see `layout-uniqueness.md`);
- design tokens from brand discovery;
- motion language paragraph;
- music direction paragraph;
- **hero frame** still (representative composition).

**Gate:** Hero frame must be approved at output resolution before scene coding begins.

### Phase 3 — Assembly

Deliverables:

- scene structure and layout;
- placeholder timing;
- all copy present and broken correctly;
- duration validated.

**Gate:** Read every line at phone size. Fix before animating.

### Phase 4 — Motion and sound

Deliverables:

- primary hierarchy animated;
- TransitionSeries wired with mixed presentations (slide, wipe, fade);
- minimum scene/transition counts per `fast-paced-output.md` for promos;
- music rough cut aligned to beats;
- designed accents at narrative peaks only.

**Gate:** Watch muted for motion. Listen blind for audio.

### Phase 5 — Obsessive polish

Deliverables:

- easing refinement;
- optical alignment;
- spacing normalization;
- transition trimming;
- mix balance;
- extended holds where needed.

**Gate:** Scrub 10 random frames — any accident is a blocker.

### Phase 6 — Critique and revision

Deliverables:

- contact sheet;
- rubric scores with evidence;
- **pro blind test** score (`pro-blind-test.md`) — must be ≤1 failure;
- revision list prioritized;
- second preview;
- re-score.

**Gate:** Shipping threshold met AND blind test passed. If not, return to Phase 5.

### Phase 7 — Delivery

Deliverables:

- final render;
- delivery report;
- honest limitations.

## Scene director card

For each scene, fill:

```md
### Scene [n]: [name]

- Purpose:
- Viewer should feel:
- Focal point:
- Copy (final):
- Enter frame / exit frame:
- Motion note:
- Audio note:
- What would make this scene cuttable?
```

If "cuttable" answer is weak, the scene stays.

## Multi-review protocol

Run these reviews in separate passes — do not combine:

1. **Story** — full watch, sound on
2. **Design** — still frames only
3. **Motion** — muted full watch
4. **Audio** — eyes closed
5. **Platform** — phone-sized watch
6. **Frame audit** — scrub slowly through entire timeline

Document findings before fixing. Fix by priority: story → readability → hierarchy → pacing → motion → brand → audio → polish.

## Director veto list

Never ship with:

- placeholder copy;
- lorem ipsum;
- wrong product screenshot;
- inconsistent logo;
- unreadable type at delivery size;
- music ending mid-phrase;
- first frame that looks like a loading state;
- CTA that appears before value is established;
- more than one visual metaphor fighting for dominance.

## When to add another revision pass

Add Pass E (or F) when:

- any rubric category is exactly 3;
- the opening or ending is the weakest part;
- brand adoption was partial;
- the user gave minimal direction;
- the video is customer-facing launch content.

Quality over schedule. State how many passes were completed in the delivery report.
