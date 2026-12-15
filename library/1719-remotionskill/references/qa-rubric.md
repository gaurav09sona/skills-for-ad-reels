# Quality Assurance and Revision Reference

Use this after the first complete preview.

## 1. Review modes

### Story review

Watch without pausing.

Check:

- Is the message understandable?
- Does the story escalate?
- Is the product or idea introduced at the right time?
- Does the ending resolve the opening?
- Is any scene redundant?

### Design review

Inspect still frames.

Check:

- hierarchy;
- alignment;
- typography;
- spacing;
- color;
- image quality;
- brand consistency;
- safe areas;
- optical balance.

### Motion review

Watch muted.

Check:

- eye direction;
- timing;
- easing;
- weight;
- continuity;
- transitions;
- holds;
- visual fatigue.

### Audio review

Listen without watching.

Check:

- voice clarity;
- music structure and emotional arc;
- production quality — does the music feel real and intentional;
- sound-design restraint and taste;
- absence of cheap UI beeps, notification sounds, or repetitive swooshes;
- clipping;
- abrupt cuts;
- emotional progression;
- whether the soundtrack stands on its own.

### Platform review

View at likely delivery size.

Check:

- phone readability;
- platform overlays;
- compression resilience;
- first-frame effectiveness;
- caption visibility;
- CTA clarity.

## 2. Common failure modes

### The result looks generic

Symptoms:

- purple gradient;
- floating blobs;
- default sans;
- glass cards;
- copy that could describe any product.

Fix:

- inspect codebase brand theme and actual brand assets first;
- adopt existing colors, fonts, and shape language before inventing new ones;
- choose one distinct visual metaphor;
- use specific copy;
- build a custom type and spacing system;
- remove generic decoration;
- feature a real product detail.

### The result looks like a slide deck

Symptoms:

- title at top;
- bullets below;
- card transitions;
- little visual continuity.

Fix:

- reduce copy;
- turn information into a visual sequence;
- use one evolving composition;
- replace bullets with progressive reveal;
- create transitions through shared elements.

### The animation feels robotic

Symptoms:

- identical duration;
- identical easing;
- all objects start together;
- no anticipation or settle;
- no rests.

Fix:

- define hierarchy;
- vary timing by weight;
- stagger groups;
- separate opacity, movement, and scale timing;
- add holds;
- remove unnecessary motion.

### The animation feels childish

Symptoms:

- excessive bounce;
- large overshoot;
- cartoon sound on every event;
- saturated colors everywhere.

Fix:

- reduce spring strength;
- use controlled easing;
- reserve elasticity for one moment;
- lower sound density;
- simplify palette.

### The animation feels AI-generated

Symptoms:

- every element fades up with identical timing;
- same spring on text, cards, and icons;
- bounce everywhere or nowhere strategically;
- motion on every beat with no holds;
- glass cards, particles, purple gradients;
- whoosh on every transition;
- timing mathematically uniform across scenes.

Fix:

- load `references/human-animation.md` and run the AI tell checklist;
- remove 50% of motion, add holds;
- vary durations by visual weight;
- split opacity/position/scale curves;
- replace springs with editorial beziers on type;
- use hard cuts and shared-element transitions;
- kill particles, orbs, and decorative glass.

### The audio feels cheap or stock

Symptoms:

- notification beeps or UI pops on most events;
- generic corporate stock music;
- the same swoosh on every transition;
- music that ignores scene structure;
- thin loop with no emotional movement;
- audio that is only tolerable when paired with visuals.

Fix:

- load `references/premium-sound.md`;
- write a sonic brief and replace loop wallpaper with arranged music;
- cut visuals to phrase boundaries and downbeats;
- build a 4–6 element sonic palette in the music's key;
- reduce SFX to narrative peaks only;
- use designed tonal impacts instead of UI sounds;
- add a silence beat before the hero reveal;
- remix levels and duck music under voice;
- listen with eyes closed and revise until the soundtrack feels intentional.

### The animation feels slow

Symptoms:

- long empty entrances;
- repeated setup;
- excessive transitions;
- copy appears word by word without reason.

Fix:

- enter closer to the settled state;
- cut redundant anticipation;
- combine beats;
- use grouped reveals;
- shorten transitions;
- cut on action.

### The animation feels rushed

Symptoms:

- text disappears before reading;
- several focal events overlap;
- no settled frames;
- CTA flashes briefly.

Fix:

- shorten copy;
- extend holds;
- remove secondary motion;
- sequence focal events;
- protect the final frame.

### The typography feels weak

Symptoms:

- too many sizes;
- timid scale;
- awkward wrapping;
- low contrast;
- type does not match tone.

Fix:

- reduce the type scale;
- enlarge the primary message;
- set manual line breaks;
- improve pairing;
- refine tracking and line height;
- increase contrast.

### The UI is unreadable

Symptoms:

- entire desktop screenshot in vertical video;
- tiny interface text;
- fast camera;
- excessive perspective.

Fix:

- crop to the active task;
- enlarge the interaction;
- reveal context progressively;
- slow the camera;
- use callouts only when necessary.

### The transition is distracting

Symptoms:

- effect becomes the main event;
- scene direction changes randomly;
- transition takes too long;
- content has no relationship.

Fix:

- use a cut;
- create a shared element;
- shorten duration;
- match movement direction;
- motivate the mask from scene content.

### The final frame feels weak

Symptoms:

- generic logo fade;
- too much empty time;
- CTA is unclear;
- no visual resolution.

Fix:

- callback to the opening;
- resolve the central metaphor;
- let the product become the lockup;
- feature one strong line;
- hold long enough for recognition.

## 3. Scoring method

Use a 1–5 score. Provide one sentence of evidence for each score.

**Elevated shipping threshold (remotionskill default):**

- no category below 4;
- average at least 4.3;
- story clarity, hierarchy, typography, motion, pacing, polish, distinctiveness, human craft, and audio
  integration each at least 4.

Example:

```md
- Story clarity — 4: The benefit is clear, but the second capability arrives before the first fully lands.
- Typography — 3: Strong headline scale, though supporting copy is too small on mobile.
- Motion — 4: Coherent horizontal language; the scene-two exit has unnecessary bounce.
```

Do not award a 5 because there are no obvious errors. A 5 requires exceptional control and fit — the
kind of frame you would frame as a still.

## 4. Revision priority

Fix in this order:

1. Story confusion
2. Readability
3. Hierarchy
4. Pacing
5. Motion continuity
6. Brand mismatch
7. Audio quality and mix
8. Typography refinement
9. Decorative polish

Do not polish a scene whose story should be removed.

## 5. Contact sheet

A contact sheet should include:

- first frame;
- hook;
- each settled scene;
- transition midpoints;
- final frame.

Inspect:

- repeated compositions;
- inconsistent margins;
- abrupt palette changes;
- weak frame-to-frame continuity;
- scenes that look empty;
- scenes that look crowded.

## 6. Final shipping checklist

- [ ] The opening is intentional.
- [ ] The core message is clear without sound.
- [ ] All copy is correct.
- [ ] All text is readable at delivery size.
- [ ] Fonts loaded correctly.
- [ ] No element clips unintentionally.
- [ ] Safe areas are respected.
- [ ] Motion has deliberate holds and varied timing — not uniform fade-ups
- [ ] No AI tells (identical springs, particle spam, glass cards, beat-synced everything)
- [ ] Scene timing has action and rest.
- [ ] Transitions are motivated.
- [ ] Product UI is accurate.
- [ ] Charts are honest and labeled.
- [ ] Audio does not clip.
- [ ] Voice is intelligible.
- [ ] Music starts and ends intentionally.
- [ ] Sound design feels designed, not like UI beeps or stock filler.
- [ ] The soundtrack holds up when listened to with eyes closed.
- [ ] The final frame holds long enough.
- [ ] No placeholder assets remain.
- [ ] No console or render errors remain.
- [ ] A preview was watched at least twice.
- [ ] Rubric threshold is met.
