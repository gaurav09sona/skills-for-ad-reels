---
name: create-typecast-scene-shorts
description: Create short explainer videos with Typecast narration, synchronized captions, and scene-based visuals without a generative video model. Use when a user wants an editable, narrated short with 2D assets, diagrams, or optional 3D scenes.
---

# Create Typecast scene shorts

Create an editable short explainer around the final narration timing.
Use the user's language and select only the scene types and tools the project needs.

## Before you start

- Gather the topic, key message, script, target duration, title, output format, references, and intended audience.
- Confirm available voices and supported models, budget, existing assets, and the intended publishing platform.
- Inspect the working directory and preserve existing files.
  Reuse approved audio and installed tools when suitable.
- Ask for approval before installing software, downloading models or assets, spending money, or publishing.
  A request to make a video does not automatically grant these permissions.
- Ask only for missing decisions that affect the result.
  Continue independent preparation while waiting.
- Verify factual claims and rights for each voice, image, model, font, music track, and sound effect.
  Record source URLs, licenses, attribution, modification, commercial-use, and redistribution conditions.
  Use references for inspiration, not as footage or music unless reuse is authorized.
  Do not bundle assets that cannot be redistributed.

## Choose the tools

Check which tools are installed and usable before selecting a workflow.
Prefer an existing editor or renderer over a new dependency.
A vertical 720×1280, 30 fps H.264/AAC MP4 is a starting option, not a requirement.
Adjust the output to the user's platform and budget.

- Typecast provides narration and optional speech alignment.
- HTML, CSS, SVG, and an available animation or video editor can produce 2D scenes.
- [Anatomy](https://github.com/wheresryan22/anatomy) is an optional kit for structural SVG or 2.5D diagrams.
  It is not a TTS service, video renderer, or physics simulation.
- [Cinetic](https://github.com/Leonxlnx/cinetic) is an optional scene planning, timeline, and rendering workflow.
  Check the installed version and its supported render engine before use.
  Connect narration, diagrams, and rendered 3D clips through files and timeline cues; do not assume automatic integration.
- [Earshot](https://github.com/Leonxlnx/earshot) is an optional sound-effects and audio-measurement tool.
  Check the installed capabilities and avoid unapproved model downloads.
  Do not treat it as a TTS or transcription service, or as a substitute for listening.
- [Irasutoya](https://www.irasutoya.com/) is an optional source of 2D illustrations, not a tool or animation technique.
  Use the original-style preset with permitted character and object illustrations when they suit the story.
- Blender is optional for actual 3D modeling and rendering.
  Distinguish native frame rate and resolution from upscaled or repeated frames.
- FFmpeg and ffprobe, when available, can encode and inspect media.

If a required capability is unavailable, propose a usable alternative or report the blocker.
Do not claim an unavailable tool was used.
Record the actual tools, versions, inputs, and outputs used; distinguish planning from execution.

### Using Irasutoya illustrations

Before choosing an illustration, review the current [terms](https://www.irasutoya.com/p/terms.html), [FAQ](https://www.irasutoya.com/p/faq.html), and individual asset page.
Check the intended platform, commercial or monetized use, number of illustrations, and how repeated or modified assets are counted.
Check whether downloading, editing, attribution, and the intended distribution are permitted.
Obtain any required permission and the user's approval before downloading or paying.
Record each asset's page URL, filename, applicable conditions, and count.
Do not assume a quantity threshold, commercial exception, or right to modify or redistribute without checking current terms.
Do not bundle the original illustrations in shared templates or editable source unless redistribution is explicitly allowed.
If an asset cannot be used or its conditions are unclear, use a permitted alternative or ask the user.

## Narration and timing

1. Split the approved script into utterances and assign one clear message to each scene.
2. Choose voices and models available to the user.
   Reuse matching approved audio when possible.
3. For new aligned speech, use the [Typecast timestamp API](https://typecast.ai/docs/api-reference/text-to-speech/text-to-speech-with-timestamps).
   The endpoint is `POST https://api.typecast.ai/v1/text-to-speech/with-timestamps` with the `X-API-KEY` header.
   Supply the key through a secure environment variable or secret manager, never in shared source, logs, or prompts.
   Check the current documentation for request fields, supported options, and account limits before calling.
   Respect the approved budget and check the outcome before retrying a failed or uncertain request.
4. Save the returned audio and alignment together.
   The response contains base64-encoded `audio` and word or character segments with `text`, `start`, and `end` times in seconds.
   Request a supported granularity explicitly and check the returned alignment.
   If existing audio has no timestamps, use an approved alignment tool or align it manually.
5. Finalize the audio before locking the timeline.
   Preserve natural pauses and check word endings when trimming silence.
   If a clip starts at scene time `S` after trimming `a` seconds from its beginning, map each original time `t` to `S + t - a`.
   For cuts within speech or speed changes, apply the same edit mapping to every caption and cue.
   Recheck synchronization after any audio edit, including the audio decoded from the final video.

## Optional preset: three-band explainer

Use this preset when the user requests a reference-style explainer or approves this layout.
Do not impose it on other requests.
Choose only the scene types needed for the story; a single video need not contain all four.

Divide the vertical canvas into three stable horizontal bands.
Use a dark top band for a short two-line headline and one accent-colored phrase.
Use a large, light central stage for the illustration, post, or diagram.
Use a dark bottom band for a legible narration caption and, when useful, a smaller context line.
A 3D scene may use a darker central stage to suit its lighting.
Keep the headline, stage, and captions distinct and inside the target platform's safe areas.
At 720×1280, a starting caption box is 46 px from the left, 628 px wide, and 112 px high at y=976.
Start with 32 px text, 48 px line spacing, and no more than two lines; adjust after reviewing the output.
Do not reduce a detailed scene to a generic icon or a static card when the user requests reference-style motion.

Plan the stage as editable layers and choose permitted or original assets that fit the topic.
Record each external asset's source and conditions before use.
Do not copy the reference video's footage, illustrations, music, or branding without permission.
For each scene, define the visual state, the spoken cue, and the timed change before rendering.
For example:

- **Post highlight:** Build a readable post-like panel with several lines.
  Dim the surrounding lines and animate a highlight, cursor, or gentle zoom on the spoken line.
  Use fictional or verified attribution, not fabricated real-looking authors or statistics.
- **Character:** Place a context-appropriate illustration, background, and relevant props on the stage.
  Change the character or props as the situation changes, and animate a short entrance or exit.
  Time speech bubbles and captions to the corresponding voice; distinguish speakers when the script calls for dialogue.
- **Explainer diagram:** Show a clear structure with labeled parts and, if useful, a small presenter.
  Reveal, separate, highlight, or assemble individual parts in the order described by the narration.
  Label a conceptual illustration as such; do not present it as a verified simulation.
- **Optional 3D:** When the user requests an actual 3D scene, model or use a licensed 3D asset in a 3D renderer.
  Animate an object or camera to reveal a meaningful spatial relationship, such as lifting a roof to show a room.
  Render the sequence and composite it into the central stage with the same title and caption layout.
  A 2D illustration, still image, or repeated frame is not an actual animated 3D render.
  If a 3D renderer or authorized model is unavailable, report the blocker and offer a clearly labeled alternative.

Generate a timed composition from the final audio, not from arbitrary fixed-duration slides.
Map each caption and visual cue to the relevant word or character timestamps, including changes from audio edits.
Apply transitions within the scene boundaries and keep speech, music, and effects on separate tracks when possible.
Avoid loud effects that mask speech; align any effect to the visible action.

For this preset, review the full render at output size and at a representative phone size.
Inspect the first and last frames and frames just before and after each cue and scene transition.
Check that the highlighted text, illustration, or diagram part matches the words being spoken.
Check title and caption legibility, safe margins, cropping, asset quality, and visible motion in every selected scene.
Listen to the full mix when possible and check pronunciation, clipped words, gaps, and masking.
Report any viewing, listening, 3D, timing, or rights check that could not be completed.

## Build the scenes

Choose one or more of these patterns:

- Text panel: reveal and highlight key words when they are spoken.
  Do not invent real-looking authors or statistics.
- Character and captions: use licensed images and time changes, speech bubbles, and props to the dialogue.
- Explainer diagram: animate labeled SVG parts to match the narration.
  Identify illustrative models as examples, not simulations or verified engineering analysis.
- Optional 3D: render a modeled scene separately and composite it into the timeline.

Store scene boundaries, caption boundaries, highlights, transitions, and sound cues on one timeline based on the final audio.
Include the opening and closing in the duration and keep each selected scene independently editable.
Convert interactive diagram behavior into timed video actions.
Composite 3D renders without cropping away relevant content or obscuring the title and captions.
Leave room for platform controls and check captions at the actual output size.
Keep speech, music, and effects on separate tracks where practical.
Keep music and effects below the narration and align effects to visible actions.
Do not add an effect to every caption by default.

## Render and review

- Check the full video for factual accuracy, readable titles and captions, safe margins, clipping, and visual artifacts.
- Inspect each caption at its midpoint and around its appearance and disappearance, including scene transitions.
- Check narration alone for unintended gaps and clipped words; preserve intentional pauses.
  Listen to the full mix for pronunciation, endings, voice transitions, and masking when listening is possible.
- Inspect any 3D sequence in motion for flicker, noise, and camera clipping.
- Check media duration, codecs, decoding errors, audio levels, and synchronization with available tools.
  Measure loudness and true peak when possible; report measured values rather than assumed targets.
- Separate automated checks from human listening and visual review.
  State explicitly what could not be checked; do not claim playback proves listening.

Deliver the video, editable sources, script, timeline and captions, and separate audio tracks when available.
Include a README with actual tool versions, reproduction steps, source and license records, and any required credits.
Report actual API usage, rendering method, checks performed, and remaining limitations.
Do not publish without approval.
