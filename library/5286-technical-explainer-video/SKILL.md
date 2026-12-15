---
name: technical-explainer-video
description: Turn model architecture, algorithm, or mathematical materials into an original narrated explainer video, usually with Manim and optionally a project-local neural TTS backend. Use for papers, technical posts, notes, diagrams, or reference videos; do not use for ordinary slide decks or edits built mainly from live-action footage.
---

# Technical Explainer Video

Create an accurate, teachable video in which the animation carries the explanation. A request to make or produce a video means completing the local production and delivering a playable video plus its editable sources; do not stop at a summary, script, or storyboard unless the user asks for one of those only.

## Choose the production mode

- **Full production:** For “make/create/produce a video.” Analyze, script, animate, narrate, render, review, and deliver.
- **Design package:** For a storyboard, visual script, or production plan. Stop after the requested planning artifacts.
- **Revision:** Inspect the existing project and video first. Preserve working choices, fix evidenced problems, then rerender and recheck the exact output.

Infer reasonable defaults instead of blocking on minor choices. Match the user’s language; assume an interested technical audience, 16:9 output, concise chapter structure, and an original restrained vector-animation treatment when unspecified. State consequential assumptions in the project log.

## Ground the explanation in the sources

Inspect every supplied article, paper, note, figure, repository, and reference clip that materially affects the result. Separate:

1. claims explicitly supported by a source;
2. derivations or calculations you verified;
3. interpretations, analogies, and simplifications introduced for teaching.

Create a claim ledger before writing narration. Include source locators such as page, section, equation, figure, timestamp, or file/line. Never animate a guessed tensor shape, architecture connection, numerical result, or mathematical implication as fact. Resolve important contradictions; disclose remaining uncertainty.

Read [references/source-analysis.md](references/source-analysis.md) when the source is dense, mathematical, multi-document, or internally ambiguous.

## Design the learning path before scenes

Define a one-sentence learning outcome, assumed prerequisites, the central question, and the misconception or difficulty the video will resolve. Reduce the material to a dependency-ordered concept spine. Prefer this narrative shape when it fits:

**question or surprise → concrete intuition → mechanism → formal statement → traced example or derivation → tradeoff/edge case → recap**

Do not mirror paper section order automatically. Papers optimize for verification; videos optimize for comprehension.

For every important spoken claim, write a **visual proof obligation**: what must visibly change on screen for the viewer to understand or believe it? If the answer is only “show the sentence,” redesign the beat.

Create a scene ledger containing at least:

- scene ID and target duration;
- teaching purpose and source claim IDs;
- narration beat;
- visual state before, visible action, and visual state after;
- persistent objects and color meanings;
- equation, dimensions, or example values used;
- transition and likely failure risks;
- review status.

Read [references/story-and-scene-design.md](references/story-and-scene-design.md) for architecture-, algorithm-, and mathematics-specific visual patterns.

Use a teacherly narrator by default unless the user requests a formal or neutral style. Speak as an attentive guide who anticipates the learner's next question, pauses before a difficult step, and occasionally uses a concrete example or analogy to establish intuition before notation. Read [references/teacherly-narration.md](references/teacherly-narration.md) before scripting when the topic contains several abstractions, derivations, or unfamiliar mechanisms.

Before implementing any scene with multiple modules, arrows, formulas, braces, or subtitles, read [references/layout-and-collision.md](references/layout-and-collision.md). Treat layout as a constrained system, not an arrangement to fix after rendering. Define the title, content, annotation, conclusion, and subtitle lanes before positioning objects. Collision-free is necessary but not sufficient: labels, icons, equations, and conclusions must retain deliberate optical breathing room at delivery resolution. A scene with unresolved overlap, near-collision, clipped text, a connector crossing an unrelated node, or content entering the subtitle lane is not ready to animate.

Also control **simultaneous semantic density**. A compact panel should normally present one primary idea plus at most one short supporting cue. When narration moves from one idea to another—such as optimizer state cost, matrix structure, and weight decay—replace or transition the panel contents instead of accumulating every prior idea in the final frame.

Do not cross-fade unrelated dense groups inside the same compact panel. Fully retire the old group before the new group becomes visible, unless their coexistence is itself the concept being demonstrated. Mid-transition density counts exactly like a stable frame.

## Make animation do the reasoning

Use Manim Community by default for equations, geometry, plots, architecture diagrams, state machines, and data flow. Use other accurate tools for plots, SVGs, or source figures when they materially improve the result; use FFmpeg for assembly and finishing.

Build an original visual system rather than copying a reference video’s frames, narration, or distinctive assets. A reference may inform high-level pacing, density, palette roles, transition logic, and types of visual devices.

Apply these invariants:

- Preserve object identity across a derivation or process. Transform and rearrange established objects instead of repeatedly clearing the screen.
- Introduce one conceptual change at a time. Keep the current focal element unmistakable.
- Give colors stable semantic roles, such as data, parameters, control, selected path, error, or invariant.
- Establish a concrete or geometric idea before compressing it into notation.
- Show the mechanism on a small traceable example before scaling to the full architecture or general formula.
- Keep meaningful motion alive, but do not animate merely to avoid stillness. Each motion should encode cause, correspondence, selection, accumulation, comparison, or change of state.
- Reserve a subtitle-safe region from the start. Do not place equations, labels, or conclusions underneath it.
- Give every processing stage its own spatial lane. A router, projection, expert bank, aggregator, and output must not share the same occupied bounding box merely because they appear at different moments.
- Route arrows from object boundaries, keep connectors behind nodes, and bend or reroute a connector that crosses unrelated text or objects. Z-order alone does not cure a geometric collision.
- Avoid “narrated slides”: long static cards, lists that appear all at once, decorative node fields, and repeated fade-to-empty chapter resets.

For model architecture, distinguish data flow, parameterized transforms, routing/control, tensor shape changes, training-only operations, and inference behavior. For algorithms, expose mutable state, one representative iteration, the invariant, termination, and complexity. For mathematics, move from objects and transformations to symbols, preserve term correspondence during algebra, and include a boundary case when it changes understanding.

## Produce audio before final timing

Write narration in short semantic beats and verify every technical sentence against the claim ledger. Define symbols before relying on them; verbalize equations naturally; avoid reading code or notation character by character unless that is the point.

Narration should sound spoken, not like a paper abstract. Vary sentence length, use occasional learner-facing questions, and name why the next idea is needed. For each substantial analogy, record what maps to the technical concept and where the analogy stops being valid. Do not use friendliness as filler or let a vivid story imply an unsupported mechanism.

Choose an audio backend deliberately. Valid options include supplied human recordings, an already configured speech service, operating-system speech, or an optionally deployed local neural TTS model. When local neural speech would materially improve privacy, repeatability, cost, or voice quality, read [references/local-tts.md](references/local-tts.md). Do not silently install packages or download model weights: explain the expected download, disk/memory requirements, hardware path, and license considerations, then obtain any authorization required by the environment.

For a newly deployed voice, generate a short audition from representative narration before synthesizing every scene. Evaluate pronunciation, accent, prosody, mixed Chinese/English terms, equations, and long-sentence stability. A model being fast or local is not evidence that its voice is suitable. If a lightweight model produces distracting regional coloring or weak Mandarin prosody, try a more neutral voice and narration punctuation, then switch to a Chinese-first backend rather than forcing the entire production through a poor voice.

Generate or obtain scene-level narration before locking animation durations. Measure the actual audio and fit scene actions to it. Do not rely on global video stretching to repair timing. If no speech synthesis or supplied recording is available, deliver the best timed animatic and narration/subtitle package, and identify the missing voice track plainly rather than claiming a finished narrated video.

Scene duration alone is not enough when a scene contains several visible operations tied to particular spoken clauses. For algorithm traces, architecture paths, derivations, or revisions prompted by audio/visual mismatch, read [references/audio-visual-sync.md](references/audio-visual-sync.md). Use named semantic beats and one shared timing artifact for animation cues, subtitles, and audio assembly. Do not schedule important events only as percentages of total scene duration. A voice, speed, punctuation, segmentation, or TTS-backend change invalidates prior within-scene cues even when the new scene duration is similar.

For multi-scene videos, treat the scene audio files and an explicit timeline as the audio source of truth. Do not assume a long authoring-engine render preserved every later `add_sound` call. Assemble or verify the final master audio independently, then scan the composited video for unexpected silence.

Build subtitles from complete clauses, not fixed character counts. Avoid punctuation-only cues, mid-word splits, excessive two-line density, and captions that duplicate large on-screen labels.

## Implement in reviewable units

Keep theme constants and reusable diagram components separate from scene logic. Render a representative difficult scene early, then low-quality previews per scene, then the full-quality master. Prefer scene-level files or clearly isolated scene methods so a local correction does not require redesigning the whole video.

For Manim projects, use `scripts/manim_layout.py` or equivalent assertions during scene construction. Validate the maximum-density state of each scene before rendering motion. Run `scripts/make_contact_sheet.py` on the composited video and inspect the original-resolution frames for every scene, transition, widest subtitle, and densest diagram. A small contact sheet is an index, not sufficient evidence by itself.

For beat-synchronized scenes, also run `scripts/make_sync_review.py` or perform the equivalent review. Inspect each important event just before its cue, at the cue, and shortly after it. The pre-cue frame should still communicate the prior state; the cue frame should begin the intended change; the post-cue frame should visibly establish the new state. A contact sheet sampled every 10–20 seconds cannot certify clause-level synchronization.

Maintain a compact project log containing the learning contract, source/claim status, visual system, scene ledger, audio timing, decisions, review evidence, and final output paths. Mark a scene complete only after inspecting representative beginning, middle, and end frames.

Read [references/production-and-qa.md](references/production-and-qa.md) before final rendering and delivery.

Read [references/rendering-and-release.md](references/rendering-and-release.md) when producing a multi-scene master, revising an existing video, composing scene audio, or preparing final delivery. A geometry, z-order, subtitle, audio, or finishing change invalidates the prior render review. Disable or invalidate render caches for verification after such changes.

## Delivery gates

Do not deliver a render as finished unless all applicable gates pass:

- factual claims, equations, dimensions, labels, and worked examples match the sources or verified derivations;
- the video fully decodes and has the intended audio stream, dimensions, frame rate, and duration;
- Chinese or other non-Latin text uses a verified font with no missing-glyph boxes;
- no important text or diagram is clipped, illegible, or hidden by subtitles;
- no two unrelated labels, nodes, formulas, braces, or panels overlap or sit at an accidentally cramped distance; connectors do not run through unrelated objects or text;
- subtitles are semantic, synchronized, and readable;
- important visual events occur with the spoken clause that names or motivates them, without cumulative drift across scenes;
- no accidental black gaps, broken transitions, frozen stretches, or abrupt audio cuts remain;
- every core concept has a visible explanatory action, not only a title card;
- opening establishes the question, ending resolves it, and the final file reviewed is byte-for-byte the file delivered.
- the delivered file was generated after the latest source, timeline, subtitle, and finishing changes; its hash is recorded in the QA report.

Perform layout review twice: once on the animation-only render and again after subtitles, scaling, padding, or other finishing. Do not use whole-frame downscaling as the sole repair for a crowded scene; fix the scene geometry first.

Use `scripts/validate_video.py` for technical inspection when FFmpeg and FFprobe are available. Its result supplements visual review; it cannot certify factual correctness, typography, clipping, or teaching quality.

## Deliverables

For full production, provide:

- the final playable video;
- editable animation source and required assets;
- narration text and subtitle file;
- a concise source/assumption note and render instructions;
- a QA report stating what was checked and any remaining limitation.

Do not hide a known weakness behind a similarity score. Readability, correctness, and explanatory value outrank superficial resemblance to a reference.
