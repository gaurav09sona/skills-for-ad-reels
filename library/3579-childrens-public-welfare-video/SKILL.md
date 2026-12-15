---
name: childrens-public-welfare-video
description: "Turn children's public-welfare or educational stories into a complete AI-video production plan: a unified character setup, character-sheet prompt, one-minute master prompt, four copy-ready 15-second video prompts, continuity safeguards, and post-production guidance. Use when a user provides a character profile, short story, or public-welfare topic and wants segmented generation with consistent characters and scenes, while narration, subtitles, and dubbing are added later."
---

# Children's Public-Welfare Short Video Generation

## Goal and triggers

Turn a children's public-welfare or educational story into one coherent visual plan, then split it into four roughly 15-second prompts that can be copied into an AI video tool. Default to a total duration of about one minute. Follow the user's duration or clip limits when they differ.

Use this skill when the user provides a character profile, short story, public-welfare topic, or educational points and wants to use Doubao or a similar AI video tool. Assume that narration, dialogue, subtitles, voiceover, and music will be added after the visual generation unless the user explicitly says otherwise.

## Core workflow principles

### Understand the whole story before splitting it

Understand the complete story and write the master prompt before writing the segment prompts. Do not mechanically cut the source text into four pieces. The master prompt must establish the protagonist, setting, full progression, message, visual style, and prohibited content before any segment is generated.

### Use a fixed four-part rhythm

Use the following default structure, with one main goal per segment:

- **Segment 1 (0–15 seconds):** establish the setting, introduce the character, and show the cause or starting point.
- **Segment 2 (15–30 seconds):** observe, try, or begin the main action.
- **Segment 3 (30–45 seconds):** focus, persist, overcome the process, or demonstrate ability.
- **Segment 4 (45–60 seconds):** show the result, natural recognition, emotional closure, and the public-welfare message.

Give every segment 2–4 calm shot beats and at least one clear visual change, such as an establishing shot, medium shot, facial close-up, hand or prop close-up, and result shot. Avoid rapid flashing, abrupt transitions, too much plot in one segment, or frequent location changes.

## Character and public-welfare representation

### Complete the character setup

Extract and make visual details explicit: name, age, gender, nationality or appearance, hairstyle, face and expression, top, bottom, shoes, assistive device or key prop, personality, interests or strengths, and physical or movement characteristics. State clothing and prop colors and visible shapes; do not write only “普通衣服” or “普通道具.”

When information is missing, add only low-risk details that do not change the core plot, and label important assumptions. Do not change the user's central character, message, or ending. Do not invent a villain, ridicule, exclusion, accident, hospital or medical scene, family tragedy, or unrelated characters.

### Represent disabled or otherwise special-needs children respectfully

When the story involves a mobility, hearing, visual, autistic, or other disability:

- Show the character's interests, abilities, effort, personality, and agency. Do not use pity or make the character wait to be rescued.
- Avoid insulting or label-based language, “normal people” comparisons, repeated emphasis on impairment, ridicule, gawking, exclusion, or excessive sympathy.
- Do not frame the character as a miracle, use an award to prove their worth, or make them perform actions that contradict the setup.
- Convey naturally that a disability may affect a specific activity without limiting a person's whole range of abilities or possibilities.

## Character reference image and visual style

### Character reference image

Generate a clear character design sheet, not a story poster. Include a full-body front view, 3/4 view, side view, key action pose, main expressions, clothing colors, key props, and assistive devices when relevant. Use it to lock the face, age, hairstyle, body proportions, clothing, shoes, props, and art style.

Choose exactly one generated image as the sole protagonist reference. Do not provide multiple inconsistent versions that can make the model blend features. Attach this instruction when sending the reference image:

> Use this character sheet as the sole reference for the protagonist. Keep the face shape, age, hairstyle, clothing, shoes, body proportions, and main props consistent in every later video. Do not use text in the image as a source of plot information; reference only the character's appearance, clothing, and props.

Default to a warm, hopeful children's picture-book animation style: soft watercolor texture, natural cinematic framing, child-realistic proportions, soft natural light, a quiet and hopeful atmosphere, and detail without excessive realism. Prefer a palette of soft blue, natural green, cream, warm yellow, and light brown unless the user specifies another style.

Avoid exaggerated big-head proportions, baby-like styling, dark horror, heavy filters, fluorescent saturation, melodrama, crying close-ups, and aggressive emotional manipulation.

## Master prompt structure

Write one complete prompt that can be copied into the video tool. Organize it in this order:

1. **Production task:** about one minute, split later into four segments of about 15 seconds; state that the tool should understand the whole story before receiving the segment prompts.
2. **Short-film title:** choose a concise title based on the character or a core object. Treat it as a project label, not as text to render on screen.
3. **Story message:** explain the public-welfare or educational point, the qualities to highlight, and the expressions to avoid.
4. **Protagonist setup:** describe appearance, age, clothing and colors, assistive device, personality, movement, expression changes, and the reference-image rule.
5. **Complete story:** write the opening environment, entrance, actions, natural reactions from others, key process, result, and final image in chronological order.
6. **Four-part outline:** state the purpose and handoff of each segment in advance.
7. **Continuity:** require the same day, location, outfit, appearance, assistive device, weather, art style, and main prop set. Give each segment an action that leads into the next.
8. **Generation limits:** generate visuals only. Do not generate narration, dialogue, background explanation, subtitles, titles, logos, watermarks, or legible text. Show certificates, books, and blackboards as visual objects without asking the model to render readable text.

## Four segment prompts

Make each segment independently copyable and start with:

> Based on the master script, unified style requirements, and the sole character reference image already provided, generate Segment X as approximately 15 seconds of video visuals.

For Segments 2–4, state the exact state at the end of the previous segment, for example: “Naturally continue from the previous segment: the protagonist is already seated beneath the tree, with the drawing board and tools placed nearby.” Write every segment in this order:

1. **Handoff state:** state where the previous segment ended and the current state of the character and props.
2. **Single segment goal:** focus on introduction, observation/action, persistence/ability, or result/closure.
3. **Shot design:** describe 2–4 concrete shots and actions, not just a plot summary.
4. **Repeated character consistency:** repeat at least the age, hairstyle, top, bottom, shoes, assistive device, and key props.
5. **End frame and handoff:** state exactly where the image holds, such as picking up a brush, revealing a basic outline, completing the final detail, or smiling naturally beside the result.
6. **Segment limits:** append:

> Generate visuals only. Do not generate narration or dialogue, and do not add subtitles, titles, logos, or watermarks. Keep the characters, clothing, props, setting, and visual style consistent with the master setup and the previous segment.

Use these shot patterns as references: Segment 1 can use an establishing shot → natural activity from others → protagonist entrance → arrival at a fixed position. Segment 2 can use a medium close-up → eye close-up → subjective view of the object → hand/tool close-up → initial result. Segment 3 can use time passing → natural changes around the character → continued action → several detail close-ups → near completion. Segment 4 can use result reveal → character reaction → natural congratulations → result close-up → warm final hold.

## Execution order

1. Extract the people, disability or special characteristic, interests and abilities, setting, actions, result, educational information, and public-welfare message.
2. Complete the visual character setup and write the character-sheet prompt.
3. Recommend that the user choose one stable character design image as the sole reference.
4. Write the master prompt, then write the four segment prompts.
5. Use the video tool in this order: master prompt → sole character reference image → “reference appearance only, not image text” → Segment 1 → generate and inspect → Segment 2 → inspect → Segment 3 → inspect → Segment 4.
6. Assemble the video and adjust shot duration first. Write narration afterward, then add voiceover, subtitles, and music. Do not put narration into the visual-generation prompts.

## Active quality checks

Before delivering the prompts or a finished plan, check:

- Age, face, hairstyle, clothing colors, shoes, assistive device, and key props stay consistent in every segment.
- Actions match the character setup. Check for face changes, age changes, outfit changes, missing props, wrong assistive-device counts, or duplicate protagonists in one shot.
- Location, season, weather, time, fixed background elements, and major trees or landmarks remain continuous. Remove unrelated towers, vehicles, or sudden day/night changes.
- No garbled text, auto-generated title, platform watermark, random English characters, or incorrect text on a certificate, blackboard, or book.
- No frozen sadness, isolation, ridicule, excessive pity, sensational conflict, miracle narrative, or out-of-setting “recovery to normal.”
- Each segment has one goal, 2–4 shot beats, a clear end frame, a natural handoff, and an explicit visual-only restriction.
- The ending is positive, natural, confident, or warm rather than dependent on a sentimental line.

## Fixed output format

For every new story, output these sections in order:

**A. Story understanding:** summarize the core plot, public-welfare or educational message, and representation boundaries.

**B. Unified character setup:** list appearance, age, clothing, assistive device, key props, personality, and movement characteristics.

**C. Character-sheet generation prompt:** provide a prompt that can be copied into an image-generation tool to make a character design sheet.

**D. Character-sheet selection advice:** explain which single image to select and state that image text must not drive the plot.

**E. Master prompt:** provide the complete, copy-ready story prompt.

**F. Segment 1 prompt:** 0–15 seconds.

**G. Segment 2 prompt:** 15–30 seconds.

**H. Segment 3 prompt:** 30–45 seconds.

**I. Segment 4 prompt:** 45–60 seconds.

**J. Post-production advice:** explain assembly, narration, voiceover, subtitles, music, and handoff considerations.
