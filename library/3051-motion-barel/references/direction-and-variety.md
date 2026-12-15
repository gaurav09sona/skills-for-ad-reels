# Art direction and variety

A summary of `creative/` (variety-rules, tone-matrix, component-forge, references, human-layer) and `playbook/` (README, 01 to 07) from the saas-motion-kit repository (MIT license, see `LICENSES/saas-motion-kit-MIT.txt`). This file is mostly used in phase 2 (storyboard), before you build anything.

The kit's core idea: a film looks "made by an AI" when every decision is the first idea that came to mind. So you set the tone first, invent at least one component per film, ban unintentional repetition, and leave two or three taste calls to the human (the user).

---

## 1. Anti-repetition rules

Rules marked **[audit]** are checked by `scripts/variety_audit.py`. The others need a human eye.

### Transitions
- **[audit]** Never the same transition on two consecutive cuts.
- **[audit]** Any given transition at most 2 times in a film under 60 s (3 times above that), unless it is marked `motif:`.
- **[audit]** At least **three different transition families** once the film has 5 cuts or more. Families: cut, carry, camera, mask, material, time.
- **[audit]** At least one **narrative** transition (cut, carry, camera or mask). A fade or a push on its own does not count.
- Every transition must answer, in a few words, "why this one, here?": continuity, contrast, cause and effect, zooming in on a detail, time passing. All 24 transitions are detailed in `references/transitions.md`.

### Entrances and eases
- **[audit]** No more than two titles in a row with the same entrance (for example `rise+fade`).
- **[audit]** At least three different eases in the film, and none on more than half of the shots.
- **[audit]** Alternate entrance directions: three "from the bottom" in a row, and the viewer notices.
- Within a single shot, stagger elements with **different** eases and directions (title in `expo.out` from the bottom, chips in `power2.out` from the left, an icon that scales up from its center).

### Rhythm
- **[audit]** Vary shot lengths: warning if more than 60% of shots share the same length (within 0.25 s).
- **[audit]** At least one **surprise** roughly every 15 s (the tool warns past 18 s without one): a sudden change of scale, a change of material, a freeze frame, silence.
- Let the music or the story place the cuts, not a fixed grid.

### Color
- **[audit]** The accent color stays rare: it dominates no more than a third of the shots.
- **[audit]** At most two accent colors per shot (background plus two accents).
- Plan one **color event** per act: the first time the accent floods the frame should mean something (the reveal, the solution, the call to action).
- The background can change once or twice per film. The same flat color everywhere feels like a slideshow.

### Components
- **[audit]** Every film contains **at least one new component** (the `new_component` column is filled in).
- **[audit]** Do not reuse a component from a recent film (`--history` option) without writing down why.
- Recoloring an old card is not inventing: it is still the old card.

### From one film to the next (with `--history`)
- **[audit]** Transitions, new components and entrances used in the **last three films** are flagged as "recent".
- Keep a personal list of "retired" effects you ban yourself from using for a while.

### Intentional repetition: the motif
Prefixing a value with `motif:` (for example `motif:logo-dot-return`) tells the tool the repetition is deliberate. A good motif comes back two or three times, keeps the same meaning each time, and **evolves**: bigger, faster or a different color on its last appearance.

### Using `variety_audit.py` on a HyperFrames STORYBOARD.md

The `STORYBOARD.md` produced by the `product-launch-video` pipeline does not include this table by default. So you add a "Shot log" section to the file with the table below, one row per shot, filled in **before** phase 3.

**What the script reads (checked in the code)**
- The **first** Markdown table whose header row contains `transition_out`. Only one such table per file. If there is none, the script stops with a message.
- The separator row (`|---|`) right after the header is skipped. The table ends at the first line that does not start with `|`.
- A row containing `…` or `...` in a cell is ignored (an unfilled template row).
- Column names must stay **in English and lowercase**, otherwise the matching rule silently stops applying. No `|` inside a cell.

**Useful columns**

| Column | Content | Rules involved |
|---|---|---|
| `#` | shot number (ignored) | none |
| `start` | shot start, `0:03.5` or `3.5`; empty = computed by adding up the durations | surprises, total length |
| `dur` | length in seconds | shot length variety, tone |
| `beat` | hook, reveal, proof, call to action (free text) | none (readability) |
| `tone` | tone of the shot, an **English keyword**: `calm`, `premium`, `urgent`, `trustworthy`… | tone vs technical choice checks |
| `entrance` | title entrance, e.g. `type-slam`, `mask-open` | three in a row; `surprise:` also accepted here |
| `transition_out` | the shot's outgoing transition; `-`, `none`, `end` or `loop` = no cut | repetitions, families, narrative |
| `ease` | e.g. `expo.out`, `power2.inOut` | at least 3, none on more than half |
| `direction` | e.g. `center`, `left`, `bottom`, `radial` | three in a row |
| `palette` | the shot's colors joined with `+`, **dominant color first** (e.g. `coral+ink`) | dominant accent, more than 3 colors |
| `camera` | e.g. `locked`, `push-in` | none (readability) |
| `components` | components on screen | none (readability) |
| `new_component` | the invented component, at least once in the film | new component, history |
| `sfx` | the shot's sound effect | none (readability) |
| `notes` | `surprise: ...`, `ref:<id>`, intent | surprises, references |

Besides the table, an `accent: <color>` line anywhere in the file (for example `- accent: coral` in the "Message and tone" block) turns on the accent rarity check. The name must be written exactly as in the `palette` column. Without that line, color rhythm is not checked (info only).

**Minimal example**

```markdown
## Message and tone
- Sentence: I want to say "..." in a ... tone, so that the viewer feels ...
- accent: coral

## Shot log
| # | start | dur | beat | tone | entrance | transition_out | ease | direction | palette | camera | components | new_component | sfx | notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0:00 | 3.5 | hook | urgent | type-slam | beat-cut-hold | expo.out | center | ink+paper | locked | wall-of-spreadsheets | | tick-rise | |
| 2 | 0:03.5 | 1.2 | reveal | bold | mask-open | graphic-match-color | power4.out | radial | coral+ink | push-in | logo | | stab | surprise: freeze + silence |
```

**Tone keywords (`tone` column)**: `calm`, `trustworthy` (reassuring), `urgent`, `playful`, `premium`, `technical`, `warm`, `bold`, `mysterious`, `celebratory`, `nostalgic`. Only `calm`, `premium`, `urgent` and `trustworthy` trigger checks in the current code; the others help readability and feed the "one tone for more than 45 s" check.

**Families recognized by keyword** (the kit's `docs/transitions/data.json` file is not copied, so the script classifies by words contained in the name): `match`, `cut`, `hold-frame` give cut; `carry`, `horizon`, `handoff` give carry; `whip`, `dolly`, `zoom`, `parallax`, `push-through`, `orbit`, `rack` give camera; `mask`, `iris`, `split`, `wipe`, `shutter` give mask; `fold`, `ink`, `dither`, `glass`, `burn`, `glitch` give material; `freeze`, `rewind`, `ramp`, `time-lapse` give time; `crossfade`, `dissolve`, `fade`, `push`, `slide`, `blur` are "generic" transitions that do not count as a family. Name your transitions with these keywords, otherwise they fall into "other".

**Running the audit**

```bash
python scripts/variety_audit.py <project>/STORYBOARD.md
python scripts/variety_audit.py <project>/STORYBOARD.md --history <folder>/.motion-ledger.json
```

- The script writes nothing in this mode. It prints `[info]` and `[warn]` lines, then the number of warnings. Exit code 1 if there is at least one warning.
- Fix what it flags or mark intentional repetitions as `motif:`, then run it again until there are zero warnings. After that, still look with your own eyes: the tool cannot see the rules not marked [audit].
- **References**: any `ref:<id>` mention in the file requires a `REFERENCES.md` next to the storyboard, with a table whose columns include `id`, `creator` and `url`, filled in. Otherwise, a warning.
- **Only after delivery** (phase 5): `--append "film-name"` together with `--history` records the film in the JSON history file (the file is created if missing). This is the script's only write. Agree on the location of this history file with the user once and for all, so it tracks every film.

---

## 2. The tone-to-visual-choices matrix

Before any effect, write at the top of the storyboard:

> "I want to say ___ in a ___ tone, so that the viewer feels ___."
> Example: I want to say "problems are caught before customers see them" in a **calm, reassuring** tone, so that the viewer feels **relieved**.

The tone then drives the choices. The rows below are starting points: you can stray from them on purpose, never by accident.

| Tone | Speed and rhythm | Eases | Camera | Color | Typography | Fitting transitions | Sound |
|---|---|---|---|---|---|---|---|
| **Calm** | long holds (2 to 4 s), few cuts | `sine.inOut`, `power1` | slow push-in, gentle parallax | low contrast, one soft accent | light weights, generous spacing | crossfade, focus iris, parallax slide | airy pads, soft ticks, room for silence |
| **Reassuring** | steady, predictable beats | `power2.out` | locked, then precise moves | the brand's primary color, neutral grays | clean sans-serif, monospaced figures | shape match cut, horizon line carry, text handoff | warm wood, marimba, confirmation "ding" |
| **Urgent** | short shots (0.4 to 1 s), accelerating | `expo.in` and `expo.out`, snaps | whip pans, crash zooms | high contrast, alert color allowed | condensed, tight, all caps | whip pan, beat cut with hold, speed ramp | ticking clock, rising pitch, hard stops |
| **Playful** | bouncy, syncopated | `back.out(1.7)`, slight overshoot (never elastic on a UI) | tilt, sway | saturated secondary colors, stickers | rounded, mixed sizes | object carry, paper fold, dither | pops, plucked strings, 8-bit bleeps |
| **Premium** | slow, deliberate, very little motion | `power3.inOut`, long tails | dolly, rack focus, macro | dark background, a single metallic or brand highlight | display serif, wide tracking | push-through, glass refraction, focus iris | deep drones, a single piano note, silence |
| **Technical** | snapped to the grid, on the beat | `steps()`, `power4.out` | orthographic, top-down, snapping | monochrome plus one signal color | monospaced, tabular figures | split stack, dither or pixel sort, cursor handoff | clicks, data bleeps, keyboard |
| **Warm, human** | natural, slightly irregular | `power2.inOut` | slight handheld-style drift | warm neutrals, skin and paper tones | humanist sans-serif, handwritten touches | ink bleed, paper fold, text handoff | acoustic, wood, light hum |
| **Bold** | big beats, big type, hard cuts | `power4.out`, `expo.out` | frontal, symmetrical, scale jumps | flat brand color fields | heavy weights, very large size | color match cut, text mask, beat cut | kick drum, sharp hits |
| **Mysterious, reveal** | hold back, then release | `power2.in` then `expo.out` | slow reveal out of black, off-center | dark, nearly desaturated, a single light source | thin, small, then huge | focus iris, text mask, freeze and rewind | risers, reversed cymbals, silence before the drop |
| **Celebratory** | quick payoff, then hold | `back.out`, confetti physics | pull-back reveal | full palette, gold and amber accents | bold display | dolly-out reveal, object carry, time-lapse | fanfare, sparkles, crowd pads |
| **Nostalgic** | slower, looping | `sine`, stepped | locked frame, zoom lines, film gate | faded, grainy, limited palette | period display type | dither, film burn (HyperFrames), paper fold | tape wow, chiptune, vinyl crackle |

### Mismatches flagged by the audit
- Calm or premium with `back`, `elastic` or `bounce` eases, or with a shot shorter than 0.7 s.
- Urgent with a shot longer than 2 s (except the intentional pause before the drop, marked `surprise:`).
- Reassuring with a glitch, VHS, chromatic aberration or distortion transition.
- More than two accents in a single shot, whatever the tone.
- A single tone for more than 45 s: info only, keep it or not, your call.

Two of the kit's mismatches are not in the code and must be checked by eye: calm or premium with more than 1.5 cuts per second, and playful in monochrome with no secondary color.

### Changing tone within the film
The tone can, and often should, change once: the pain is urgent, the reveal bold, the proof reassuring, the call to action warm. Log the tone shot by shot in the `tone` column, and the audit checks each row against its own tone. See also `references/tones-and-laws.md`.

---

## 3. Inventing a component (the forge)

A component is any visual unit that carries meaning: a card, a gauge, a character, a machine, a ritual. A library runs dry when all you do is pick from it. **Rule: every film contains at least one component never made before**, logged in the `new_component` column.

### The 15-minute recipe
1. **Verb.** What does the product do at the moment of proof? A single verb: checks, reconciles, forecasts, syncs, approves, protects, translates, schedules, alerts, untangles.
2. **Metaphor.** What real-world object or ritual performs that action? List five and keep the least obvious one that still reads instantly. Example for "checks": a proofreader's red pen, an airport X-ray belt, a sommelier tasting, a metal detector, **a lighthouse beam**.
3. **Primitive.** Which interface element carries it? (card, row, chip, gauge, chart, cursor, notification, avatar, timeline, map, document). Example: lighthouse beam plus **table rows**.
4. **Twist.** One unexpected property that makes it memorable: a material, a law of physics, a personality trait, a change of scale. Example: the beam leaves the rows lit after it passes, and the faulty row **refuses to light up**.
5. **Truth check.** Does it show what the product actually does? Is the data plausible, at demo scale? Could a customer point to the real feature?
6. **Motion signature.** Give it a move that belongs to it alone (not a generic fade) and write it in the log. Example: the rows light up in a sweep with `steps(12)`, the faulty row blinks twice, then turns coral.

### Forge prompts (combine two)

| Axis | Prompts |
|---|---|
| Material | paper, clay, glass, neon tube, thread, liquid, sand, snap-together bricks, receipt paper, magnets |
| Physics | falling piles, springs, magnetism, conveyor belt, pendulum, domino chain, scale, pressure gauge |
| Character | a UI element with eyes, a tired spreadsheet, a boss made of the old process, a helpful drone, a peeling sticker |
| Scale | macro (a pixel, a digit), miniature diorama, a city made of dashboards, a planet of tasks |
| Ritual | stamping, signing, sealing, weighing, sorting mail, tuning an instrument, a relay baton pass |
| Game | loot boxes, health bars, level map, boss fight, combo counter, trophy, save point |
| Data | a chart that turns into a landscape, numbers falling like rain, a comparison as a multi-lane road, a heat map as a weather report |

### Forged examples
- Spots anomalies: **lighthouse rows**, a beam sweeps across a table, the faulty row stays dark. Readable in one second: "the one that won't light up" is the story.
- Replaces a manual process: **a boss made of the old process** (paper wings, calculator belly) with a health bar. The pain becomes a character you want to see beaten, with no text.
- Tidies chaos: **loose boxes, then piles, then four neat checked stacks**. Before and after in one continuous shot.
- Syncs across devices: **beads orbiting** between a cloud and a window. The motion is the sync.
- Forecasts: **bars that only grow when facing the camera**. Attention creates the forecast, a little magic trick.

### Avoid
- Recoloring an old card and calling it new.
- A metaphor that needs a caption to be understood: move on to the next one on the list.
- A component that implies a capability the product does not have.

---

## 4. The seven-step playbook and the five phases of motion-barel

The playbook splits a film into seven steps, each closed by a **gate**: a human decision before moving on.

| # | Kit step | The human decides | The agent produces | motion-barel phase |
|---|---|---|---|---|
| 1 | Brief | one message, format, length, sound | `BRIEF.md` | **1. Prompt** |
| 2 | Components | real or imagined interface, for each element | component inventory, captured brand tokens | **1. Prompt** (inventory); capture and rebuild happen in phase 3 |
| 3 | Theme | one theme out of 2 or 3 candidates | a theme board in the brand's colors | end of **1. Prompt** or start of **2. Storyboard** |
| 4 | Storyboard and creative pass | message and tone, key beats, new component, motifs | `STORYBOARD.md` with log, clean audit, sketch page | **2. Storyboard** |
| 5 | Build | timing notes | HyperFrames composition and snapshots | **3. Animation** |
| 6 | Sound | music, sound effects or intentional silence | beat grid and mix | **4. Sound** |
| 7 | Delivery | final sign-off | render, masters per use, loop check | **5. Delivery** |

Rules that apply at every step: one message per film (if you need "and", make a second film); show rather than caption; never invent a capability, a customer or a number; everything must be deterministic and readable at any instant (seek-safe).

### Useful details per step

**Brief (phase 1).** Five things before any drawing:
1. A message that fits on a sticky note.
2. Where it will play: LinkedIn or X feed (1:1 or 4:5, 30 to 60 s, muted autoplay, must work without sound); trade-show booth screen (16:9, seamless loop, often muted); website hero (16:9 or 21:9, 8 to 20 s, loop); launch keynote (16:9, music and voice, 60 to 120 s).
3. The length, set by the story: about 40 to 50 s for four beats, 5 s for a logo sting.
4. The sound: music, voice-over, sound effects only, or silence.
5. The source of truth: the product page or the documentation, and nothing else.
Avoid: listing every feature; opening on the logo (open on the viewer's pain, the brand lands at the drop).

**Components (phase 1).** If the real interface is clean, current and on-brand: capture it (`npx hyperframes capture <url>`) and rebuild 3 to 6 key components in HTML. Otherwise: imagine 3 to 6 components in the brand tokens, each showing **one** true capability, simplified. Inventory: one **proof** component (the moment the product does its job), two or three **supporting** components (list, chart, notification, command bar), the **brand** elements (official logo files only, colors, fonts).

**Theme (phase 1 or 2).** Shortlist two or three visual directions suited to the audience and the channel, have the key proof frame redrawn in each one with the brand and the real components, then choose from those frames, not from generic examples. The kit's gallery and `pick_themes.py` are not copied into the skill.

**Storyboard (phase 2).** Four beats carry almost any product film:

| Beat | Role | Typical length |
|---|---|---|
| Hook | the viewer's pain, in their own words | 0 to 8 s |
| Reveal | the product arrives, on the musical drop | a moment of about 1 s |
| Proof | the product does its one job, a human decides | 12 to 20 s |
| Call to action | sign-off, one line, one action | 6 to 9 s |

Mandatory creative pass before the sketch page: the "Message and tone" sentence; the log filled in (section 1); the audit run and clean; at least one `new_component` and one `surprise:` roughly every 15 s. Gate: the audit is clean, and the sketch page reads like a story with the sound off. Checks: can the viewer follow without reading? Is there a frame people would want to share (that is the proof, protect its screen time)? Does every frame have a focal point and at least one moving element?

**Build (phase 3).** HyperFrames contract: a single paused GSAP timeline registered on `window.__timelines["main"]`; timed elements as `class="clip"` with `data-start` and `data-duration`; animate transforms and opacity, not `top`, `left` or `letter-spacing`; everything depends on time (no `Date.now()`, no unseeded `Math.random()`, no network call at render time). In 3D (Three.js), compute every pose from `t` and render on the `hf-seek` event; `NeutralToneMapping` keeps brand colors from turning pastel. Loops: identical first and last frames, ambient motion in whole cycles (`sin(2π · n · t / LOOP)`). Check after every change with `lint`, `snapshot` and `check` (see `hyperframes-cli`). Gate: the user signs off on the timing in the preview.

**Sound (phase 4).** Pick one sonic identity and stick to it. Music first: choose or generate the track **first**, extract its beat grid, cut on the bars, land the reveal on the drop (in that case the music decision moves up to phase 1 and the grid is used from phase 2 on). Sound effects only: short, warm, tuned sounds (marimba or wood block in a single key, 1 to 2% reverb); `scripts/warm_sfx.py` synthesizes a starter set. Silence: legitimate for a booth or a muted feed, without replacing the sound with text. Avoid: pure sine bleeps, alarms for errors in a friendly brand, breathy pads, metallic risers. Meta's MusicGen runs locally, but its weights are licensed CC-BY-NC 4.0: drafts and non-commercial use only. Delivery level for web and social: -16 LUFS integrated, true peak ≤ -1.5 dBTP, by fixed gain (`scripts/livraison.py`, see `delivery-and-standards.md`); do not use `loudnorm` to deliver. Gate: the user signs off on the mix against the picture.

**Delivery (phase 5).** Render big (4K), then downscale and encode (H.264, Lanczos scaling, `+faststart`, normalized audio). For a loop, compare the first and last frames (mean difference close to 0). For pixel art, downscale with `flags=area`. Name masters by use, for example `product-booth-loop-1920x1080.mp4`. The kit's `deliver.sh` and `loop_check.py` scripts are not copied; check the exact `hyperframes render` options with `hyperframes-cli` before use. Gate: watch the delivered file on the target device (a phone for a feed, the actual screen for a booth). After delivery, record the film in the audit history (`--append`).

---

## 5. Visual references: inspiration only

`creative/references.md` gives **no list of videos** to study: it is a method for learning from real films without copying them. Use it as a lead, never as a model to reproduce.

**Rule: every reference is credited by name and link, and you borrow only the grammar, never the assets.**

| Borrow (grammar) | Do not take (assets) |
|---|---|
| Rhythm: cuts per 10 s, pace of the first 3 seconds, placement of the hold | their footage, screenshots or screen recordings |
| Structure: hook, reveal, proof, call to action; placement of the surprise | their music, sound effects, voice-over |
| A type of transition (shape match cut, whip into a UI) | their characters, mascots, logos or copy |
| A camera idea (over-the-shoulder high angle, pull-back reveal) | a signature style so close it could pass for theirs |

- Use a reference to set a target ("our hook cuts as fast as theirs"), then make your own film. Blending two or three references beats copying one.
- Credit in three places: a `REFERENCES.md` next to the storyboard (id, creator, title, link, what is borrowed); `ref:<id>` in the notes of every shot involved (the audit checks it); a credit line on publication.
- Never republish or keep someone else's video or frames. Only study videos you can legally watch. Downloading may breach a platform's terms: every download needs the user's approval, case by case.
- To measure rhythm, the kit uses `breakdown.py` (hard-cut detection), not copied into the skill. Fades, whips and dips to black are not cuts and have to be logged by hand.

Visual leads from the playbook (step 3), by audience, to be taken as directions, not templates: developers, keyboard command palette, code diff, terminal; finance and operations, editorial data, clean dashboard, banknote-style guilloche; broad, friendly B2B, claymation studio, bento grid, mascot; booth and big screen, 3D depth, isometric world, pop-art halftone; premium and keynote, dark keynote, glass magnifier, rack focus.

---

## Appendix: the human layer (generated people)

`creative/human-layer.md` describes how to insert **generated fictional people** into a product film.

**Conditions in motion-barel, before anything else:**
- It requires the **fal** service (paid image and video generation, models Nano Banana 2, Seedance 2.0, Kling O3 Pro, Bria for background removal) and produces **generated faces**.
- It is **forbidden without the user's written consent**, given for the film in question.
- **Never an identifiable real person**, nor anything "in the style of" someone.

The kit's principle: every shot with a person also touches the other two corners of a triangle, the product teaching a step, and a camera or 3D move that links the two. A face with no product moment looks like a stock-photo ad.

Suggested formats: over-the-shoulder high angle into the screen (the screen is the real HTML interface composited onto a tracked green screen), portal cards a customer steps out of, a hand touching the interface matched to the click, a small cut-out presenter walking across a giant interface, the metric reflected in someone's glasses.

Truth rules: generated people are actors, not customers (no testimonial, no name attached to a quote); the end card says so ("The people in this film are AI-generated characters."); the product shown is always the real product, never a generated imitation.

Compositing rules: locked camera in generated shots (all motion happens in HyperFrames); let the composited screen overscan by about 3%; enter and exit the real footage on a gesture; sync with `data-media-start`; every `<video>` a direct child of the root; generated footage stays out of the repository, only the shot file needed to regenerate it is kept.
