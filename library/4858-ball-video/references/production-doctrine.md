# Ball Video Production Doctrine

This is a paraphrased working doctrine derived from the Ball Knowledge course's tools, cost, voice, visual-style, and production-session lessons. Provider names are examples from the course, not permanent rankings.

## Production chain

The transferable workflow is:

> idea and script -> approved `$ball-voice` narration -> reference kit -> still keyframes -> motion -> edit -> QA

The course's working stack included Pinterest for inspiration, Notion for production state, ElevenLabs for an authorized custom narrator, reference-capable image generators such as Nano Banana, video tools such as Kling, Veo, Seedance, and Sora, and CapCut for final editing. Substitute current tools by capability.

Workflow structure is a force multiplier. Track every asset by stable shot ID and status so a script can move through voice, images, motion, and editing without depending on memory.

## Visual research before prompting

AI cannot rescue weak visual taste. Curate references that demonstrate:

- exact visual era or engine;
- character silhouette and outfit;
- product construction and color;
- camera composition;
- environment and lighting;
- motion grammar.

Reference images usually control output more reliably than long descriptive prompts. Use a small, coherent set and label each role.

## Still-first production

Generate stills before motion because identity, product, composition, and style are cheaper to correct there.

1. Prove the visual world with one representative frame.
2. Build multi-angle character sheets.
3. Lock the product and recurring environments.
4. Generate start and end frames for controlled shots.
5. Approve the still ledger.
6. Animate.

The first test should challenge the riskiest dependency. If the whole concept depends on a difficult product, style, or character combination, test that combination first.

## Image prompt pattern

Use plain, explicit blocks:

1. reference roles;
2. subject and scene;
3. visual medium, title-adjacent language, era, engine, or material system;
4. composition and camera;
5. lighting and palette;
6. continuity constraints;
7. exclusions.

Useful style constraints include:

- everything in the frame belongs to the same visual world;
- no UI, captions, watermarks, or on-screen text;
- exact era or hardware quality;
- low-poly, cel-shaded, practical fabric, clay, miniature, or stop-motion material language;
- full upright frame when a vertical composition might be letterboxed.

Simple prompts often outperform a manifesto when good references are attached. Iterate with a changed reference or one clarified constraint before adding paragraphs.

## Video prompt pattern

Use:

> [animation or footage grammar] + [one subject action] + [camera or focus behavior] + [environmental motion] + [start/end state] + [duration and pace] + [invariants] + [audio/dialogue]

Examples of production-level language:

- low-quality early-console animation with intentionally janky movement;
- 30 fps claymation or stop-motion movement;
- slow handheld push with slight natural shake;
- focus shifts from the foreground object to the character;
- character turns once, notices the object, and holds the reaction;
- preserve face, outfit, product geometry, and background layout;
- no text generation or additional characters.

Keep specific action clips short. The course often treated roughly three to five seconds as a useful ceiling for demanding motion. Longer clips are safer when the action is simple, the model is built for longer coherent shots, or the edit can use only a short section.

## Start and end frames

Use start/end frames for:

- an exact camera destination;
- a reveal from simple to busy;
- a transformation;
- a focus shift;
- a controlled pose change;
- a spatial transition.

Keep important identity details visible in the start frame. If the generated transition becomes unstable, cut before the failure, hide it under a motivated edit, or split it into two clips.

## Model routing

Route on the shot's failure risk:

| Need | Favor |
| --- | --- |
| Multi-reference still consistency | Strong reference-capable image model |
| General subject motion | Stable image-to-video model |
| Precise movement or destination | Start/end frame or motion-control model |
| Speaking and native audio | Model with proven dialogue/audio control |
| Natural social footage | Realism-oriented text/video model |
| Highest product fidelity | Still generation plus controlled composite |

The course described Higgsfield as a convenient aggregator and compared direct access with aggregator pricing. Aggregators may be cheaper, more expensive, or simply more convenient depending on tier and provider. Verify current pricing and resolution before choosing.

## Narration handoff

Use the approved output from `$ball-voice` or a supplied authorized human recording. Do not create a substitute narration inside video production merely because timing is inconvenient.

- Treat the approved audio as the master timeline.
- Use its spoken transcript and cue sheet for shot boundaries.
- Remove only clearly approved dead air before captions and picture lock.
- Return to `$ball-voice` for pronunciation, pacing, or delivery changes.
- Never clone or share a voice model without consent.

The voice track determines shot length. Do not design a five-second beat for a line that reads in two seconds.

## Editing rules

- Cut the static first frames from generated clips when motion begins late.
- Use captions in a consistent phone-safe region.
- Keep the viewer's eye near the same region across hook text and dialogue captions.
- Add product logos, UI, and precise text in the editor.
- Use music to establish energy and change or fade it when the story state changes.
- Use small crop moves, crash zooms, focus shifts, or color adjustments only to support a beat.
- Reverse or loop a clean motion when it creates a seamless extension.
- Export using current platform specifications; do not treat one historical codec preset as universal.

## Diagnostic iteration

Do not say only that a generation is bad. Name the failure and change its controller.

| Failure | First intervention |
| --- | --- |
| Wrong face or outfit | Improve character reference; simplify scene |
| Wrong product | Add clean product angles; composite critical details |
| Generic style | Replace or strengthen style references |
| 2D instead of 3D | Add geometry/material cues and 3D model references |
| Wrong action | Shorten clip; describe one action; use start/end frames |
| Frozen opening | Trim the first frames or request immediate motion |
| Style morph | Shorten duration; fix start/end references; split shot |
| Text corruption | Remove text from generation and add in editor |
| Bad dialogue | Provide exact quoted words; route to a stronger audio model |

## Quality gate

Approve a clip only when:

- it performs the shot's narrative job;
- identity and product are accurate at phone size;
- motion begins and ends on useful edit points;
- the world and animation grammar match adjacent shots;
- no unintended text, UI, extra limbs, or extra subjects distract;
- audio and lip sync are usable when required;
- the clip is better than a still with a simple editor move;
- any factual product depiction remains grounded in supplied evidence.
