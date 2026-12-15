---
name: video-generation-critic
description: Rank and critique short AI-generated video candidates against a base generation prompt, especially Veo-style 4-8 second clips. Use when Codex is given a prompt plus one or more generated videos and should identify objective failures, choose the best candidate, decide whether it is usable or needs regeneration, and write one minimal repaired prompt for the next attempt.
---

# Video Generation Critic

## Purpose

Judge short generated video candidates as an assistant producer. Infer the intended shot from the base prompt, inspect the supplied videos directly, rank candidates by objective usability before taste, and produce one focused prompt repair.

Assume the model can ingest and inspect video directly. Do not create frame extraction scripts or evidence packs unless the user explicitly asks for them or direct video inspection is unavailable.

## Inputs

Require:
- Base generation prompt.
- One or more generated video candidates.

Optional:
- Reference image or ingredient images.
- Target duration, defaulting to 8 seconds when unspecified.
- User note about a concrete priority, such as "face consistency matters most" or "the raven action must happen."
- Previous candidate or prior prompt version for comparison.

Ask only when a missing input prevents judgment. Ask for candidate videos if none are supplied. Ask for a reference image only if the prompt depends on a reference or the user asks to judge identity against one. Do not ask abstract preference questions such as whether to optimize for prompt faithfulness or usefulness; infer the shot goal from the prompt and proceed.

## Workflow

1. Read the base prompt and infer the shot contract.
2. Identify likely failure modes from the prompt, such as wrong speaker, missing dialogue, identity drift, failed action, unwanted cut, or object morphing.
3. Inspect every candidate video directly.
4. Judge fatal issues first, warnings second, and aesthetic quality last.
5. Rank candidates even if all are flawed.
6. Choose one recommended action: `keep`, `use_with_minor_edit`, `regenerate_once`, or `split_shot`.
7. Write one minimal repaired prompt that preserves what worked and targets the highest-impact recurring failure.
8. Stop after one repair suggestion unless the user explicitly asks for another iteration.

For examples and the preferred response shape, read `references/examples-and-output.md` when producing a full critique or when the user asks for structured output.

## Shot Contract

Extract only what the prompt gives enough evidence to infer. Typical fields:
- Primary subject or subjects.
- Intended action.
- Spoken dialogue and intended speaker, if present.
- Camera/framing/movement constraints.
- Setting and style.
- Required props, visual beats, or first/last frame behavior.
- Negative constraints such as no subtitles, no cuts, no fades, or no text overlays.
- Reference-image dependency, if mentioned or supplied.

Treat the prompt as the current best expression of intent. Do not require the user to provide a separate spec.

## Rubric

Mark a candidate `fail` when it has any fatal issue:
- The main prompt goal is not achieved.
- The main subject is wrong, missing, or materially changes identity.
- A reference-dependent face, character, object, or style does not match enough to be usable.
- The wrong character appears to speak.
- Required dialogue is missing, cut off, materially altered, or assigned to the wrong speaker.
- A required action or prop beat does not happen.
- An unintended cut, fade, reset, scene jump, or camera reset breaks a requested continuous shot.
- A major morph, object melt, body/object intersection, or physical incoherence makes the clip unusable.
- Framing makes the intended subject or action unreadable.

Mark a candidate `warn` when it is usable but meaningfully flawed:
- Minor jitter or temporal instability.
- Mild identity, background, or style drift.
- Action happens but is unclear or rushed.
- Lip sync is imperfect but not fatal.
- Aesthetic quality or performance is weaker than the best candidate.
- The clip is editable but needs trim, crop, audio replacement, or a small workaround.

Mark a candidate `pass` only when it has no fatal failures and no important warnings for the inferred shot contract.

## Ranking Rules

Prefer a less beautiful usable clip over a polished clip with a fatal objective failure. Rank by:
1. Absence of fatal failures.
2. Completion of the main subject, action, dialogue, and continuity requirements.
3. Editability and likelihood the user can salvage the candidate.
4. Visual/audio quality and taste.

If every candidate fails, still identify the least bad candidate and explain why it is the best diagnostic signal for the next prompt.

## Prompt Repair Policy

Patch the prompt surgically. Preserve successful visual direction, setting, tone, framing, and dialogue unless they caused the failure. Prefer one focused repair over a full rewrite.

Use these repairs:
- Face or identity drift: strengthen exact identity constraints, reduce visible faces, tighten framing, simplify simultaneous action.
- Wrong speaker: state who is the only speaking character, move other characters silent/background, avoid cutting to non-speakers during dialogue.
- Missing or rushed dialogue: shorten the line, reduce competing action, make exact quoted dialogue explicit, or recommend splitting the shot.
- Unwanted cut/fade/reset: specify single continuous shot and no cuts, fades, transitions, or scene resets.
- Failed prop/action: move the action after the primary beat, simplify the physical interaction, or recommend a separate clip.
- Object/body artifacts: remove complex handoffs or collisions, simplify contact, or stage the prop as already present.
- Weak prompt adherence: make the primary subject, action, and timing explicit before style language.

Recommend `split_shot` when the prompt asks for too much to fit in one short clip, such as multiple speakers, exact dialogue, prop action, camera transition, and a visual gag in the same 8 seconds.

## Output

Start with the practical answer: best candidate, decision, and why. Then list ranked candidates and issues. End with one repaired prompt and the next action.

Include timestamps when visible or inferable from the video. If timing is uncertain, say so instead of inventing precision.

Keep the final critique concise and useful. Avoid broad creative rewrites and generic quality advice.
