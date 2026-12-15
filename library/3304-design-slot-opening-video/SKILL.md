---
name: design-slot-opening-video
description: Design, analyze, and generate short slot-game opening cinematics and entry animations, defaulting to 6 seconds. Use for 老虎機 or slot opening hooks, reference-video breakdowns, non-template concept variants, attention choreography drafts, causal transitions into playable reels, Seedance prompts, 即夢/Jimeng English timecoded production descriptions, 12-panel storyboards, and storyboard image generation. Trigger when the user asks about 開場動畫、進場動畫、visual hook、注意力編排、Seedance 描述、即夢／即梦／Jimeng 描述、分鏡、故事板，or multiple structurally different slot-opening concepts.
---

# Design Slot Opening Video

Design the opening as a short causal event that becomes gameplay. Do not begin from a reusable plot formula.

## Bind to the frozen game

Opening videos for a produced game are stage 4 of the pipeline: Frozen Plan → Concept Studio → Concept Release (Visual Lock) → Production Run → Opening Video. Any deliverable that compiles an opening prompt or generates video requires a `<game-root>` containing `visual-production/visual-bible.json` (schema 2.0 with `themeId`, `style`, `palette`, `rules`, `conceptPaths`), a `manifest.json` whose `visualBibleHash` equals the SHA-256 of the visual bible bytes, and the `assets/` files the manifest lists. If any check fails, output `{"status":"planning-gap","missing":[...],"reason":"..."}` and stop. Reference-video analysis is exempt and needs no game-root.

Follow `references/visual-bible-binding.md` for injection rules, reference-image selection, the `video-production/` contract, generation commands, and the regeneration limit. Never send an improvised chat prompt to the generator; compile prompts into `video-production/opening-prompts.json` first, and keep `actualPrompt` identical to the persisted `compiledPrompt`.

## Load the right references

Read these files completely when their condition applies:

- Always read `references/core-method.md` and `references/attention-choreography-principles.md` before creating or revising a concept.
- Read `references/eight-reference-openings.md` when analyzing reference videos or deriving principles from existing openings.
- Read `references/variation-and-antipatterns.md` when producing two or more versions, or when the user says the work feels formulaic.
- Read `references/seedance-prompt-spec.md` before writing a Seedance generation description.
- Read `references/visual-bible-binding.md` whenever a game-root is provided, before compiling prompts, selecting reference images, or generating video.
- Read `references/jimeng-prompt-spec.md` before writing an 即夢／即梦／Jimeng description. When exact formatting calibration is needed, also read `references/jimeng-format-example.md`; copy its reporting shape, never its dragon plots.
- Read `references/storyboard-spec.md` before writing a shot-by-shot storyboard or generating a storyboard image.
- Read `references/worked-examples.md` only for calibration or when the user asks about a related case. Treat every example as evidence, never as a structure to reskin.

## Preserve the design constitution

Apply all of these rules:

1. Create the event before naming or counting attentions.
2. Make the first meaningful beat pose an unfinished visual question, an unstable change, or immediate kinetic tension.
3. Connect every change with visible cause and effect. Rewrite chains that can only be described as “A, then B, then C.”
4. Use attention choreography as a way to inspect and direct the viewer’s gaze after the event exists. Never fill “first attention / second attention / third attention” slots.
5. Let a character prove identity or ability through consequential action, not a detached pose.
6. Make the answer physically become the slot interface. Reuse the same objects, energy, impacts, paths, or characters across the transition.
7. Preserve at least one meaningful tempo change: acceleration, deceleration, impact, delayed click, comic silence, staggered collision, or release.
8. Keep every frame readable at mobile size: clear silhouettes, controlled darkness, legible motion. When bound to a game, the hue family and material language come verbatim from the visual bible's `style` and `palette`; brightness and saturation are a readability floor, not a default look. Do not confuse dark cinematic contrast with quality.
9. Finish with a readable playable hero state while motion still has residual life.

## Treat the short third attention seriously

Recognize a short third attention as an emotional rewrite, not a third storyline and not a mandatory field.

- Let the preceding event cause it.
- Make it readable in a few frames to less than roughly half a second.
- Use it to change how the viewer feels about the event: surprise, confidence, embarrassment, delight, magical misbehavior, or another concise reaction.
- Return attention to the causal action through gaze, motion, object trajectory, sound, or the next physical consequence.
- If the user explicitly requests three attentions, ensure three distinct, causally connected focal handoffs are actually visible. Reject a decorative reaction with no function.
- If the user does not specify a count, actively look for a valuable brief emotional rewrite, but do not force one into a story that is clearer without it.

Do not pick “surprise after the answer,” “smirk before the answer,” or “comic mistake” as preset options and then reverse-engineer a reskin. Those are observed functions from examples, not templates.

## Execute the workflow

### 1. Normalize the brief

Determine the theme, duration, aspect ratio, world, active subjects, powers or materials, required slot elements, visual tone, audio needs, and requested deliverables.

Use these defaults when unspecified:

- Duration (unbound drafts only): 6 seconds. Bound generation defaults to 8 seconds per version.
- Aspect ratio (unbound drafts only): 16:9. Bound generation defaults to one 16:9 and one 9:16 version.
- Look (unbound drafts only): bright premium commercial game CGI with soft colored shadows and clear silhouettes. Bound work inherits the visual bible's `style` and `palette` instead.
- Main animation starts in action; exclude rules pages and Play-button dwell time.
- Final playable hero state occupies about the last 0.5–1.0 second.

Ask only when a missing choice would materially change the concept. Otherwise make a scoped assumption and state it.

### 2. Inspect references when provided

Inspect the actual videos or frames rather than inferring from filenames. Record shot timing, camera direction, speed curve, performance, force feedback, attention movement, visual impact, and how motion becomes the slot interface.

Separate transferable principles from surface imagery. Do not recreate a reference merely by changing its character.

### 3. Create a visual problem and causal event

Write the event in natural language without attention labels. Establish what is incomplete, unstable, blocked, approaching, escaping, misaligned, transforming, or about to collide.

Make each action alter the next condition. Ensure the proposed answer can also produce the cabinet, reels, symbols, paylines, controls, or final character placement.

### 4. Trace attention after the story exists

Follow the event beat by beat and note:

- What change is easiest to see now?
- What visible reason moves the eye elsewhere?
- How does the new focus continue, block, reinterpret, or solve the original event?
- Does a short reaction change emotion without opening a new storyline?
- How does attention return to the main cause or continue into the slot transition?

Only after this pass, summarize the observed route with arrows. The route is a diagnostic, not a generator.

### 5. Write the attention choreography draft

Present the director idea before expanding it into production detail:

1. Give the concept a specific title.
2. Describe the continuous event in readable narrative paragraphs.
3. Explain the key gaze handoffs and their visible causes.
4. Describe any brief emotional rewrite with its cause, approximate duration, emotional function, and return path.
5. End with the observed attention movement, emotion/tempo curve, and physical mapping into the slot.

Do not split the draft into first, second, and third attention headings. Let the narrative reveal how many attentions actually exist.

### 6. Design timing and transition

Allocate time from the event’s needs rather than an equal three-act template. Keep every beat legible at mobile size. Use the same material and momentum to build the slot interface; avoid an unrelated white flash, black frame, or hard UI cut.

### 7. Differentiate requested variants

Create every version independently before comparing them. Afterward, audit the observed focus movement, visual problem, dominant camera family, tempo curve, transition physics, emotional turn, and slot mapping.

For multiple versions, require meaningful structural differences across at least three of those dimensions. Reject variants that only change subject, environment, color, or particles.

### 8. Produce only the requested deliverables

Use these delivery modes as routing, not story templates:

- Reference analysis: timeline, camera, speed, performance, force, observed attention movement, hook, transition, transferable principle.
- Concept proposal: narrative event, attention choreography draft, causal chain, slot mapping, tempo/emotion, and post-hoc difference audit.
- Seedance prompt: follow `references/seedance-prompt-spec.md`.
- 即夢 prompt: follow `references/jimeng-prompt-spec.md`; for multiple versions, precede them with a Chinese attention-difference summary, then give each Chinese-titled version as one complete quoted English prompt with style paragraphs, continuous timecodes, `AUDIO:`, a version-specific `No...` paragraph, and a positive physical-Slot-transition constraint.
- Storyboard: follow `references/storyboard-spec.md`.
- Storyboard image: first write and validate the storyboard, then use the available image-generation tool to render one 16:9 sheet.
- Bound generation: follow `references/visual-bible-binding.md` — write `opening-direction.json` and `opening-prompts.json`, run `dreamina multimodal2video` with manifest reference images, record the `submitId` in `generation-log.json` immediately after submission, poll `query_result`, download, then complete the log record. Default output is two versions per opening — `aspectRatio` 16:9 and 9:16, 8 seconds each, `--model_version seedance2.0mini --video_resolution 720p`. At most one retargeted regeneration per version.
- Full package: deliver the attention choreography draft first, then the prompt format for the user’s named platform, storyboard, and requested image. Do not output both Seedance and 即夢 unless requested.

## Validate before delivery

Reject or revise the work if any statement is true:

- The story was produced by filling attention slots.
- The opening has effects but no visual question or causal tension.
- A character performs separately from the event.
- A focus change has no visible handoff.
- A claimed third attention has no cause, emotional function, or return.
- Multiple versions share the same underlying event with different skins.
- The slot interface appears by unrelated hard cut.
- The image is too dark or visually dense for a commercial game.
- The final playable state has insufficient screen time.
- An 即夢 deliverable omits the Chinese multi-version difference summary, English timecoded prompt, AUDIO paragraph, version-specific No paragraph, or positive physical-Slot-transition constraint required by the requested format.
- Storyboard panels are attractive individually but discontinuous as a film.
- A bound deliverable was generated without `video-production/opening-prompts.json` on disk, or `python .agents/skills/design-slot-opening-video/scripts/validate_video_production.py <game-root>` reports errors.

When a storyboard is saved as Markdown, run:

```powershell
python scripts/validate_storyboard_spec.py <storyboard.md>
```

Treat script success as format evidence only. Perform the semantic checks above yourself.

When a bound video package is delivered, run:

```powershell
python .agents/skills/design-slot-opening-video/scripts/validate_video_production.py <game-root>
```

Treat script success as provenance evidence only. Perform the semantic checks above yourself.
