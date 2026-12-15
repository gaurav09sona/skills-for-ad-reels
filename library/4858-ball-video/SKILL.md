---
name: ball-video
description: "Plan, prompt, generate, iterate, or critique stylized AI video clips using the Ball Knowledge production workflow: reference-led image generation, character and product continuity, concise style prompts, controlled start/end frames, model routing by motion and audio needs, narration timing, and edit-ready shot QA. Use when the user invokes /ball-video or $ball-video, supplies a Ball storyboard, asks for image-to-video or text-to-video prompts, wants visual clips generated, needs Higgsfield, Kling, Veo, Seedance, Nano Banana, Sora, ElevenLabs, or CapCut workflow guidance, or wants AI footage diagnosed. For avatar-led product UGC, use $ball-ugc instead."
---

# Ball Video

Turn an approved storyboard into consistent, editable AI footage. Default video generation to Seedance 2.5 (`seedance_2_5`) as this collection’s configurable starting preference. Honor a later named model or verified required capability unavailable on that default; keep image and standalone narration routing separate.

## Required reference

Read [references/production-doctrine.md](references/production-doctrine.md) completely before planning, generating, or critiquing footage.

## Inputs and scope

Prefer an approved `$ball-storyboard` handoff containing:

- approved narration audio, exact spoken transcript, and `$ball-voice` cue sheet;
- visual concept and continuity bible;
- reference manifest;
- shot ledger and still prompts;
- motion intent and estimated timing.

If the narration is missing, route it to `$ball-voice` before final timing or generation. If other inputs are missing, create a compact production brief before generating. Do not use this skill to rewrite the story. Route script work to `$ball-script` and substantial visual concept work to `$ball-storyboard`.

For avatar-led product reviews, try-ons, unboxings, or testimonial-like synthetic creators, use `$ball-ugc`.

## Workflow

### 1. Discover current production tools

Before generation, inspect the tools available in the current environment. Prefer a connected Higgsfield or other media-generation tool when it can perform the requested job. If no video generator is callable, still produce provider-ready prompts and a generation ledger, then state the missing integration clearly.

Capabilities, pricing, credit rules, duration limits, resolutions, and model names change frequently. Verify current provider documentation before recommending a paid plan, quoting cost, or committing a large batch.

### 2. Validate references and continuity

Confirm that every recurring character, product, and location has usable references. Generate or request the character sheet and product angles before expensive motion attempts.

Assign attachment roles explicitly. Do not attach an unlabeled folder and hope the model infers priority.

### 3. Generate and approve stills first

Work in dependency order:

1. style test frame;
2. recurring character sheets;
3. product and recurring environment masters;
4. high-risk start and end keyframes;
5. remaining stills;
6. motion generations.

Approve identity, product accuracy, composition, and visual style before animating. A beautiful incorrect still becomes an expensive incorrect clip.

### 4. Write model-ready prompts

For image generation, preserve the storyboard's concise reference, scene, style, camera, continuity, and exclusion blocks.

For video generation, specify only what must change:

- animation or footage grammar;
- one primary subject action;
- camera movement or focus behavior;
- environmental motion when important;
- start/end state;
- duration and pace;
- audio or dialogue requirements;
- invariants that must remain fixed.

Use exact quoted dialogue for models expected to speak. Do not make a short clip perform several independent actions, camera moves, and transformations.

### 5. Route by shot requirement

Choose tools from current capabilities, using the course's routing as a starting heuristic rather than permanent truth:

- reference-heavy still generation: a strong multi-reference image model;
- ordinary image-to-video motion: a model with reliable subject and style preservation;
- specific action or camera destination: start/end-frame or motion-control model;
- native speaking or environmental audio: a video model with dependable audio generation;
- realistic social-native footage: a model tuned for natural handheld realism;
- narration: an approved real voice recording or an authorized custom voice model;
- final assembly: a short-form editor such as CapCut or the user's current editing stack.

Run a low-cost test on the riskiest shot before batching.

### 6. Iterate diagnostically

When a clip fails, classify the failure before changing the prompt:

- identity drift;
- product deformation;
- style drift;
- wrong action;
- wrong camera behavior;
- frozen first beat;
- bad transition between start/end frames;
- generated text corruption;
- audio or lip-sync failure;
- physically implausible motion.

Change one controlling variable at a time. Shorten the duration or split the shot when the action is overloaded. Composite or hide a transition in the edit when generation cannot preserve it cleanly.

### 7. Prepare the edit

Align shots to the narration's actual timing. Trim static opening frames so motion begins immediately. Use music, captions, color, focus, and small camera moves to sustain attention without masking weak footage.

Keep captions in a consistent safe area and add text in the editor, not the image model. Preserve a clean product close and export in the platform's current accepted format.

## Output

When planning or prompting, default to:

1. **Tool route** by shot and why.
2. **Asset prerequisites** still missing.
3. **Generation ledger**: shot, still prompt, video prompt, references, model, duration, settings, expected result, fallback.
4. **Test order**: first frame, first motion test, batch order.
5. **Edit map**: voiceover timing, trim points, captions, music, transitions, CTA.
6. **QA report** with pass, retry, composite, or kill for every clip.

When generation tools are available and the user asked to generate, execute the plan and return the actual assets plus the ledger. When only planning was requested, do not spend credits or generate media.

## Never do

- Spend generation credits when the user requested only prompts, planning, or critique.
- Generate the full batch before approving the style and identity test.
- Treat the course's May 2026 model ranking or pricing as timeless.
- Animate an incorrect product or inconsistent character sheet.
- Ask one clip to perform a whole paragraph of actions.
- Depend on AI-generated captions, interface text, or precise logos when compositing is safer.
- Hide failed identity, product, or claim accuracy behind attractive motion.
- Clone or use a person's voice without authorization.
