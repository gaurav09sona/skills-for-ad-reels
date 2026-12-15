---
name: sin-city-filmcraft
description: Analyze reference films and shot databases, then develop, storyboard, produce, review, and finish original feature-length or short-form films with graphic-noir, high-contrast monochrome, selective color, hard-boiled narration, comic-panel framing, stylized violence, and expressionistic sound. Use when users mention Sin City/罪恶之城 as a visual or directing reference; align a real shot database; plan a complete movie, screenplay, sequence structure, director bible, department package, production schedule, shot list, illustrated storyboard, lighting/VFX/sound/post workflow, live-action shoot, or AI-video pipeline; render shot-level storyboard/video assets; or critique footage against this style system.
---

# Sin City Filmcraft

Translate the films' observable craft into an original graphic-noir directing and production system. Default to the full requested runtime: when the user asks for a movie or complete film, build a feature-length workflow rather than reducing the idea to a teaser or short. Preserve technique, not protected expression: never copy character identities, plot beats, signature dialogue, production designs, or an identifiable sequence of shots.

## Route the request

- For **reference analysis**, inspect the supplied media and read [observed-analysis.md](references/observed-analysis.md). Separate direct observation from inference.
- For **an existing `shot-detail.csv`/JSON or illustrated storyboard database**, also read [storyboard-data-workflow.md](references/storyboard-data-workflow.md), validate the schema, audit its evidence boundaries, and derive only aggregate transferable grammar.
- For **a complete feature film**, read [feature-film-production.md](references/feature-film-production.md), [style-system.md](references/style-system.md), [writing-sound.md](references/writing-sound.md), and [templates.md](references/templates.md).
- For **a new short film, scene, or style bible**, read [style-system.md](references/style-system.md) and [writing-sound.md](references/writing-sound.md).
- For **shot lists or storyboards**, also read [storyboard-data-workflow.md](references/storyboard-data-workflow.md) and [templates.md](references/templates.md).
- For **video generation, live-action shot execution, dailies review, or scene assembly**, also read [video-production-workflow.md](references/video-production-workflow.md) and [templates.md](references/templates.md).
- For **reviewing generated or filmed footage**, load the relevant references, identify the single largest style break, and propose one controlled revision pass.

## Inspect reference media

When local video is available:

1. Probe its duration, resolution, frame rate, streams, and subtitle availability.
2. Run `python scripts/analyze_reference_video.py <video> --output-dir <dir>` when `ffmpeg` and `ffprobe` are available.
3. Visually inspect the generated overview and at least three contiguous samples: dialogue, transition/reveal, and action/climax.
4. Listen to or inspect representative audio where possible. If dialogue cannot be transcribed, analyze delivery, density, turn-taking, narration placement, and sound hierarchy without inventing exact wording.
5. Label claims as `MEASURED`, `EXTRACTED`, `ASSISTED`, `OBSERVED`, or `INFERRED`. Label new-project choices `ORIGINAL DESIGN` and verified properties of selected assets `ACCEPTED ACTUAL`.

Do not claim whole-film shot statistics from sparse sampling. Do not treat subtitles, recollections, or web summaries as direct observation of the supplied cut.

## Align a storyboard database

When `shot-detail.csv` is available:

1. Run `python scripts/storyboard_pipeline.py audit-reference <shot-detail.csv> --output <audit.md>`; use `--scene <id>` for contiguous scene review.
2. Confirm representative-frame availability and read each row's `evidence_note` before using camera, movement, dialogue, character, lighting, sound, or performance fields.
3. Inspect contiguous rows and their frames. Do not infer dramatic function from whole-film averages alone.
4. Create a transfer ledger: `finding → evidence → dramatic function → original transformation → new-film rule → forbidden imitation`.
5. Build the new film in a separate original production database using [production-shot-template.csv](assets/production-shot-template.csv).

Reference timecodes and pixel statistics may be measured while OCR, character mapping, shot scale, movement, technical camera package, blocking, performance, lighting, and sound remain assisted or inferred. Never collapse those authority levels. Never use reference frames as generation identity/location authority, and never preserve an identifiable reference shot sequence.

## Work at feature-film scale

For a complete movie, maintain this hierarchy:

`film → act/movement → sequence → scene → setup → shot → take/generated asset`

Do not jump from premise directly to hundreds of shot prompts. Progress through approval gates:

1. Lock the creative brief, runtime target, production mode, budget band, audience/rating boundary, and delivery format.
2. Lock the story engine, character arcs, narrator map, sequence spine, ending, and originality transformations.
3. Lock the director bible: visual arc, camera rules, performance rules, selective-color ledger, sound arc, VFX method, and forbidden looks.
4. Build the numbered scene ledger and validate causality, runtime, location load, cast load, day/night load, stunts, VFX, and sound requirements.
5. Test representative dialogue, action, night exterior, composite, and narration scenes before principal photography or full AI generation.
6. Prepare department packages, schedule, shot lists, storyboards/previs, continuity ledgers, safety plans, and post workflow.
7. Execute and review in scene or production-day batches while preserving the approved full-film canon.
8. Finish through assembly, picture edit, VFX, voice/ADR, sound design, score, grade, accessibility, QC, and mastering.

Treat a 60–120 second proof-of-concept only as a look/continuity test unless the user explicitly requests a short film.

## Build the original style contract

Before writing shots, define:

- **Audience experience**: one sentence describing what the scene should do to the viewer.
- **Moral pressure**: the impossible choice or corrupt system bearing down on the protagonist.
- **Subjective narrator**: whose damaged interpretation controls image and sound, and where it may be unreliable.
- **Graphic rules**: tonal bands, black coverage, permitted accent colors, silhouette conditions, texture, and forbidden looks.
- **Camera rules**: default lens family, height, stability, movement triggers, and allowed exceptions.
- **Editing rules**: baseline shot duration, acceleration point, punctuation holds, and transition vocabulary.
- **Performance rules**: gesture scale, eyeline behavior, stillness, and when physicality replaces speech.
- **Sound rules**: voice, ambience, key effects, score palette, silence policy, and subjective distortions.
- **Originality locks**: new setting, new character engine, new central dilemma, and at least one formal departure from the references.

Change at least three expressive axes from the reference films: world/era, protagonist archetype, plot mechanism, moral conflict, signature color, sound palette, or framing motif.

## Design scenes before shots

For each scene:

1. State its function: establish, deepen, reverse, or pay off.
2. Express its value turn, such as control to exposure or loyalty to betrayal.
3. Choose the audience's viewpoint and the narrator's degree of reliability.
4. Give the scene one graphic premise, such as “the witness exists only as a white edge inside black rain.”
5. Give it one sound premise, such as “all city noise narrows into a faulty neon buzz before the lie is spoken.”
6. Map `entry image → pressure → decision → graphic rupture → consequence image`.
7. Only then create the shot list.

## Construct each shot

Record:

`Project/scene/shot/version/status | duration | narrative job | start state | trigger | visible action | reaction | end state | characters/performance/dialogue | scale/angle/lens/capture | support/move/stop | staging | source light/tonal masses/accent | environment | sound layers | edit in/out | identity/location authority | continuity in/out | originality lock | prohibitions | safety/VFX | storyboard/video paths/status | review | accepted actual`

Apply these constraints:

- Use one dominant graphic idea and one primary camera move per shot.
- Motivate extreme angles, silhouettes, and accent color with power, knowledge, danger, memory, or guilt.
- Keep spatial geography readable before abstracting action into panels and inserts.
- Let performance or narration carry psychology; do not make every layer equally loud.
- End on a stable, observable state that the next shot can inherit.
- Treat stylized violence as consequence and moral punctuation, not decorative spectacle.

## Produce storyboards and video

Use this batch loop for both live action and generated video:

`locked scene card → canonical production rows → storyboard keyframe(s) → visual approval → shot clips/takes → actual-asset review → continuity update → scene assembly`

1. Validate the original production CSV and build a batch with `python scripts/storyboard_pipeline.py build-batch <production-shots.csv> --output-dir <dir> --scene <id>`.
2. Generate or draw the representative keyframe first. Approve identity, geography, tonal masses, semantic accent, light direction, contact, hands, atmosphere, and originality.
3. Produce one shot or tightly coupled action unit per clip/take. State exact start, action, one camera move, stop point, and observable end.
4. Review the actual first frame, decisive action, and last frame; record duration, usable handles, defects, and `accept/conditional/revise/reject`.
5. Write the selected asset's observed result as `ACCEPTED ACTUAL`. Update the next shot from that actual, not from the old prompt assumption.
6. Assemble the scene, audit runtime and causality, then turn over pickups, VFX, ADR, Foley, score, grade, and the final continuity state.

For a feature, use scene or continuity-cluster batches. A reference audit is not a production batch, a storyboard prompt is not an accepted image, and a video prompt is not an accepted clip.

Match execution to the user's verb:

- If asked to **plan** or **write** storyboards/video, deliver the validated production database and batch package.
- If asked to **make/render storyboard frames**, use the available image-generation, drawing, or previs capability after reading its tool-specific instructions. Produce at least one representative frame per required shot, inspect it, save/version it, and write `storyboard_path`, status, review, and accepted actual back to the production database.
- If asked to **make/render video**, do not stop at prompts. Use the available video-generation or live-action production capability after storyboard approval; produce shot-level clips/takes, inspect the complete clip, save/version it, and write `video_path`, status, review, and accepted actual back before creating dependent shots.
- If the environment lacks an actual image/video renderer, deliver the executable batch and state precisely which assets remain unrendered. Never label planned prompts as completed media.

## Write dialogue and narration

- Give narration a present-tense sensory hook, a judgment, and a concealed wound.
- Favor concrete nouns, active verbs, compressed syntax, parallel construction, and image-bearing comparisons.
- Make spoken dialogue shorter and more tactical than narration.
- Use silence, refusal, or an object action as the final line of an exchange when stronger than a quip.
- Let character voices differ in rhythm and vocabulary; do not give everyone the same hard-boiled cadence.
- Never reuse or lightly paraphrase memorable lines from the reference films.

## Design visual effects and finishing

- Plan clean subject mattes, hair/coat edge behavior, contact shadows, rain interaction, and reflections before stylization.
- Build a coherent grayscale image first; add selective color only after luminance hierarchy works.
- Reduce the frame to two or three major tonal masses. Preserve intentional midtones for skin, smoke, wet surfaces, and depth.
- Use halation, grain, scratches, glow, or comic texture sparingly and consistently.
- Audit every composite for floating feet, mismatched grain, soft matte edges, inconsistent rain direction, and impossible light spill.
- Protect faces, hands, weapons, vehicles, signage, and screen direction in AI-generated sequences.

## Design sound as narrative

Build five layers: `voice → environment → signature object/action → score → designed absence`.

- Keep narration intelligible and intimate without flattening the world beneath it.
- Use rain, engines, ventilation, electricity, distant sirens, or room tone as continuous spatial glue.
- Give each scene one signature sound object.
- Exaggerate only the impacts that change power or consequence.
- Thin the mix before a decisive action; restore the world after the consequence lands.
- Avoid continuous wall-to-wall music and generic trailer booms.

## Deliver in this order

Unless the user asks for a narrower artifact, output:

1. **Director judgment**: scene function, value turn, viewpoint, intended audience experience.
2. **Originality statement**: what is inherited as technique and what is deliberately changed.
3. **Style contract**: visual, camera, editing, performance, dialogue, and sound rules.
4. **Story/scene map**: dramatic beats and graphic ruptures.
5. **Execution artifact**: shot list, storyboard prompts, lighting plan, sound cue sheet, or AI-video prompt batch.
6. **Continuity and QA**: planned states, asset paths/status, observed accepted actuals, locks, risks, and review checklist.

For a complete feature, expand the delivery into staged packages rather than pretending the entire film can be safely executed from one prompt:

1. Development package and sequence architecture.
2. Screenplay/scene ledger and runtime audit.
3. Director bible and visual/sound progression.
4. Department briefs, tests, breakdown, schedule, and safety/VFX plan.
5. Scene-batch shot lists, storyboards, lighting, sound, and continuity records.
6. Dailies/asset review, edit map, post turnovers, grade, mix, QC, and masters.

## Quality gates

Reject or revise the plan if any answer is “no”:

- Is the story original without the visual treatment?
- Does each stylized choice express viewpoint, power, or consequence?
- Can the scene be followed with the sound off?
- Can the power turn be understood from staging before dialogue?
- Does selective color carry a stable dramatic meaning?
- Are dialogue and narration doing different jobs?
- Does sound preserve space and consequence rather than merely add impact?
- Is the action geography established before fragmentation?
- Are compositing and continuity constraints explicit?
- Has the plan avoided copied names, lines, plot beats, props, costumes, and shot sequences?
- For a feature, does the style evolve across acts instead of remaining at maximum intensity for the entire runtime?
- Are scene numbers, character/prop states, color meanings, screen direction, time, weather, wounds, VFX status, and sound motifs maintained in canonical ledgers?
- Are schedule, safety, coverage, data management, and post requirements feasible for the declared production mode?
- Does every imported database claim preserve its evidence authority instead of presenting an inference as measured metadata?
- Does every production shot have one action, one primary camera move, a stop point, and an observable end state?
- Were storyboard and video assets reviewed at full frame/clip level, with accepted actuals written back before downstream generation or shooting?
