---
name: kling-4-prompting
description: Write, revise, or troubleshoot English video prompts and storyboards for Kling 4.5 Preview, Kling 4.0 and 4.0 Flash. Choose a model for text, first and last frames, references, keyframes or footage edits. Covers shot timing, dialogue and subtitles. No generation or API calls.
license: Apache-2.0
metadata:
  author: "Adapted from aedev-tools / Michael Nahmias"
  version: "1.2.0"
---

# Kling AI Video Prompting

Turn the user's creative intent into ready-to-paste English video direction. Do not query accounts, upload files or submit jobs. Include settings advice only when requested or needed to explain a constraint. See [sources and version boundaries](references/sources.md).

## Understand the brief and select a mode

Preserve supplied subjects, action order, exact dialogue, content language, duration, framing, and deliberate visual choices. Keep simple scenes simple. Ask only about ambiguities that materially change the result, such as which person to replace or which image is the endpoint. Infer ordinary creative choices and state material assumptions outside the prompt.

Honor the named version. Interpret “Kling 4.5” as **Kling 4.5 Preview**. Check other versions or providers against their own documentation. When only “Kling” is specified, choose by the roles the model must receive. A video analyzed to write a text brief needs no video input unless the user wants it bound as a reference or edited directly.

| Required inputs or intent | Choose when the version is open |
| --- | --- |
| Text alone, a fixed opening image, or a fixed opening and ending pair | **4.5 Preview** where available. Of these variants, only 4.5 supports a single clip lasting 31–45 seconds. |
| Identity, product or style references, multiple independent images, video or voice references, Elements, or edits to footage | **4.0 Omni Reference**, subject to its input limits. |
| An ending image alone or intermediate image states | **4.0 Keyframes**. Keep timeline images separate from Omni reference uploads. |
| HDR | **4.0** only where the selected mode and resolution explicitly support HDR. |
| Speed or cost is the priority | **4.0 Flash** only if the inputs fit, at 720p for 3–20 seconds. For an explicit 4.5 draft see [capabilities](references/capabilities.md). |

**4.5 Preview** accepts text or a first frame with an optional last frame. Never repurpose a likeness, style sheet or lone ending as the opening. It has no intermediate image slots, Omni references, voice or video inputs, Elements, footage editing or HDR. Dialogue and sound direction in text are distinct from uploaded audio. Use natural descriptions of the opening and ending in the prompt. Keep frame assignments outside it.

For a compatible 4.5 brief, draft without checking membership. If timing or settings are needed and unspecified, the eligible member defaults are 30 seconds and 1080p. Do not pad a simple prompt or infer a five-second duration. If access is known to be unavailable and the version is open, name a compatible 4.0 variant when one fits. When requirements conflict, explain the tradeoff and offer feasible choices before changing a named version, dropping inputs, shortening or splitting the video.

## Read only the relevant references

- Omni references, multi-view character or product sheets, recreation, or footage edits: [references and editing](references/references-and-editing.md).
- Multiple shots, first/last/middle images, or loops: [shots and keyframes](references/shots-and-keyframes.md).
- Duration, output settings, access issues, draft upgrades or input limits: [capabilities and input limits](references/capabilities.md).
- Illustrations or a failed prompt: the relevant section of [examples and revisions](references/examples.md).
- Current availability or conflicting documentation: [sources and version boundaries](references/sources.md).

Do not load every reference for an ordinary single-shot request.

## Write the prompt

Write all prompt headings, asset-role descriptions, scene direction, action, camera, lighting, timing, audio instructions, and preservation requirements in English, even when the conversation or brief is in Korean or another language. Translate the user's intended direction faithfully rather than copying non-English instructions into the final prompt.

Keep an already suitable English prompt intact unless a rewrite is requested. For a revision, change only what the brief or a concrete conflict requires. For new work, establish the opening composition, follow the action through its visible result, then add camera movement, physical effects, lighting and sound where useful. Give a short shot one primary camera move. Translate qualities like "premium" into visible details such as soft side lighting on a matte surface. Omit unsolicited narration, captions, claims and prices.

When animating a supplied photo, focus on movement and preservation rather than reinventing its appearance. Distinguish a subject turning in front of a fixed camera from a camera orbiting the subject. Keep continuous takes, cuts, camera movement, and subject movement unambiguous.

For complex requests, use the following progression without empty sections or unnecessary headings:

1. **Asset roles:** in Omni, the contribution and preserved attributes of each confirmed upload ID.
2. **Scene:** subject, space, style, light, and composition.
3. **Progression:** ordered actions; timing, camera, transitions, and final state when useful.
4. **Audio and on-screen text:** dialogue, ambience, sound effects, music, and any requested subtitles or signage.

Describe the desired state positively before adding exclusions. If subtitles or background music are unwanted, explicitly exclude each. Preserve requested music or subtitles instead of automatically banning them. Do not append a generic list banning faces, hands, watermarks, or other unrelated features. Use short exclusions when needed to prevent style mixing or unwanted reference carryover, while preserving the user's explicit constraints.

### Dialogue, sound, and exact text

Keep speech, lyrics and visible text in their intended language, including newly written lines. Preserve supplied wording and spelling verbatim unless the user requests a change. Quote the lines and describe the speaker, language, placement and behavior in English. For example, the woman says softly in Korean, "아직 기억해?"

Tie each line to its speaker. Add voice tone, pace, emotion, or accent where useful, and allow time for pauses and reactions. If the script cannot fit the duration, explain the conflict and offer a longer clip or a shortened script without silently rewriting the supplied words.

Distinguish ambience, sound effects, music, and complete silence. No dialogue is not the same as silence. Voice profiles reference a speaker's voice; do not describe them as background-music or sound-effect uploads.

For verbatim dialogue captions, keep speech in the audio direction and suggest a clean picture with a separate timed subtitle track. If the user wants subtitles rendered in the video, specify exact text, placement, readability and speech timing. Show a requested short title once. For signs or labels, specify the object, attachment position, spelling and duration. Check spelling and timing in the result.

## Check before returning

- Is all direction in the final prompt English, with non-English text limited to intentional speech, lyrics, on-screen copy or supplied identifiers?
- Can the actions and dialogue fit the requested duration, and do timed intervals cover it?
- Do simultaneous camera instructions or preservation and replacement requirements conflict?
- Does every @ID correspond to supplied media and the actual upload order?
- Do multiple references demand conflicting versions of the same attribute?
- Do identity, product geometry, props, eyelines, screen direction, space, and lighting continue across cuts?
- Are model-specific, entry-specific, total-asset, and shared-video limits satisfied?
- Are coming-soon features and unverified provider options clearly conditional?

For a failed result, revise the instruction most closely related to the failure first and explain why briefly. Exact identity, spelling, timing, and motion require checking the generated output.

## Return the result

When the request can be completed, lead with one English prompt in a fenced text block. Follow with only necessary reference assignments, interface settings, or material assumptions. Distinguish model, duration, resolution, and aspect-ratio settings from creative direction inside the prompt.

The final copyable video prompt must be English regardless of the conversation language. Keep explanations, questions, and settings notes outside the prompt in the user's conversation language. Do not automatically add a translated duplicate. Preserve intentional non-English speech and exact visual copy as described above. Offer alternatives only when requested or when a meaningful creative choice requires them.

If media was not inspected, disclose reliance on the user's description. If upload IDs are unresolved, first consider whether a complete prompt can use ordinary descriptions; otherwise label it as a draft awaiting mapping. Never invent uploads or voice IDs and present them as a runnable prompt.

This skill authors and reviews prompts. Video generation requires a separate request and available tools. Do not claim that examples are generated results, benchmarks, or measured credit savings.
