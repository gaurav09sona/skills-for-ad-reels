# Production and Quality Assurance

Read this reference once the learning design and scene ledger are ready, and again before delivery.

## Recommended project shape

Adapt names to the workspace, but keep the concerns separate:

```text
project/
  project.md             learning contract, decisions, scene ledger, status
  notes/claims.md        source-backed claim ledger
  script/                narration and timed visual script
  scenes/                animation source organized by scene
  assets/                figures, SVGs, fonts, data
  audio/                 scene narration and mastered track
  audio/timeline.json    explicit scene-audio start times when needed
  subtitles/             editable subtitle source and final SRT/VTT
  previews/              low-resolution scene renders and contact sheets
  qa/                    probe reports, sampled frames, review notes
  layout/                optional layout manifests and collision reports
  outputs/               final video and handoff package
```

Do not duplicate large source materials into the deliverable unless needed for reproducibility and permitted by the user.

## Audio-first timing

1. Lock the claim sequence and draft narration by scene.
2. Select and audition the narration backend; for a new local neural model, follow [local-tts.md](local-tts.md).
3. Generate or record scene audio.
4. Measure exact durations and update the scene ledger.
5. Design action beats around the spoken clauses. For event-rich scenes, define named semantic beats and derive action cues from their measured speech starts rather than total-scene percentages. Read [audio-visual-sync.md](audio-visual-sync.md).
6. Add brief reading holds where a formula or dense diagram needs them.
7. Render scenes to the measured durations.

Prefer changing animation timing or narration wording over time-stretching the assembled master. Small audio cleanup or transparent padding is acceptable; global retiming often produces flat motion, odd pauses, and chapter gaps.

## Manim implementation guidance

- Put frame, palette, font, stroke, and spacing constants in one theme module or section.
- Create reusable constructors for recurring objects such as tokens, modules, tensors, arrows, braces, axes, and captions.
- Split long videos into independently renderable scenes or scene methods.
- Use `TransformMatchingTex` or equivalent correspondence for symbolic derivations.
- Use trackers and redraw logic for relationships that truly vary continuously.
- Keep labels attached to their objects during transforms.
- Test the selected CJK font through the actual renderer, not only through an operating-system font listing.
- Render a difficult representative scene early: dense labels, equations, moving paths, and subtitles expose most pipeline problems.
- Add named object groups for nodes, connectors, annotations, titles, and subtitle-safe bounds. This makes geometry assertions and targeted review possible.
- Add named semantic bands for local annotations and scene conclusions. Validate both collision freedom and minimum optical separation; a zero-overlap result alone does not certify polish.
- Declare the semantic groups visible in each stable panel state. For compact panels, treat more than two simultaneous groups as a reason to simplify or stage the information over time.
- For state replacement inside a compact panel, inspect the fade midpoint. Prefer non-overlapping exit and entrance intervals for unrelated groups, and validate their planned visibility windows.
- Define a scene-wide z-order contract. Keep ambient textures below panels, panels below content, connectors below nodes, labels above node bodies, and titles above all authored scene content.
- After changing geometry or composition logic, invalidate or disable the renderer cache for the verification render. A stale cached segment can make a failed layout appear fixed, or a fixed layout appear unchanged.
- After changing audio, subtitle timing, or finishing, rebuild the delivery master even when the animation master did not change.

Before animating a dense scene, run bounding-box assertions using `scripts/manim_layout.py` or an equivalent helper. The script should fail on accidental overlap or out-of-bounds placement. It does not replace rendered inspection because glyph shapes, arrow curves, strokes, and transform midpoints may still collide.

Use draft quality for iteration. Use the intended final resolution and frame rate for the last visual review because line weight, glyph rasterization, and clipping can change.

## Finishing

Assemble scenes with intentional cuts or transitions. Prefer holding an established diagram across a narration bridge to inserting an empty black gap. Normalize audio conservatively, preserve intelligibility, and avoid background music unless it supports rather than masks the technical explanation.

Use a constant frame rate for broad playback compatibility. H.264 video and AAC audio in MP4 are sensible defaults unless the user requests another format.

Create subtitles from complete semantic clauses. Inspect the rendered captions, including punctuation and mixed Chinese/Latin/math text. Subtitle generation based only on character counts tends to create broken phrases.

## Review sequence

Review the exact final candidate in this order:

1. **Source pass:** spot-check all central claims, numbers, equations, labels, and example traces against the claim ledger.
2. **Scene pass:** inspect the beginning, middle, and end of every scene, plus every transition.
3. **Typography and density pass:** inspect dense frames and all non-Latin text for missing glyphs, clipping, overlap, and subtitle competition. Also inspect near-collisions and accumulation: small labels crowded against large conclusions, text too close to panel edges, separate hierarchy levels that visually read as one line, or several previously explained ideas remaining visible in a small panel.
4. **Layer pass:** verify that translucent panels never dim their own contents, lines do not draw over labels, and animation transforms have not changed the intended z-order.
5. **Motion pass:** watch at normal speed for static-slide stretches, unexplained motion, repeated frames, abrupt resets, and insufficient reading holds.
6. **Audio pass:** listen for missing words, unnatural equation reading, hard cuts, silence gaps, clipping, and level inconsistency.
   Also listen for teacherly cadence: motivated transitions, varied sentence rhythm, clear returns from analogy to mechanism, and no long run of abstract claims without a concrete anchor.
7. **Technical pass:** full decode, stream inspection, duration/frame-rate check, and optional black/silence/freeze scans.
8. **Final identity pass:** confirm the reviewed file is exactly the file copied or linked for delivery. Any mutation invalidates the previous review.

Also compare output and source modification times or run `scripts/verify_release.py`. A successful old render is not evidence for current source files.

Generate contact sheets or sampled frames across the entire timeline. Use `scripts/make_contact_sheet.py` when available. Do not review only attractive keyframes selected from successful moments, and do not approve a dense scene from the contact-sheet thumbnail alone—open it at original resolution.

For named beat cues, additionally generate a synchronization review with `scripts/make_sync_review.py`. Review consequential events before, at, and after their cue. This is mandatory after a user reports audio/visual mismatch or after changing voice, speed, backend, punctuation, or beat segmentation.

## Hard delivery gates

All applicable items must pass:

- complete decode;
- intended video and audio streams present;
- no tofu/missing glyphs;
- no critical clipping or subtitle occlusion;
- no unintended object-object, label-object, or connector-object intersections at stable or transitional frames;
- no foreground panel, mask, dimmer, or overlay obscures content that should be legible;
- no unsupported central claim or incorrect worked example;
- no accidental black chapter gaps;
- subtitles contain meaningful clauses and remain synchronized;
- opening question and ending answer are both present;
- final output is playable outside the authoring environment.

## Diagnostic rubric

Use the rubric to direct iteration, not to excuse a hard-gate failure:

- factual and mathematical correctness: 25;
- explanatory structure and traced reasoning: 25;
- visual causality and continuity: 20;
- pacing and information density: 10;
- typography and subtitle readability: 10;
- audio and technical integrity: 10.

Write one sentence of evidence for each score. Improve the weakest high-impact category first. A visually similar render that fails readability or correctness is not the better version.

## Automated inspection

Run:

```bash
python scripts/validate_video.py outputs/final.mp4 --require-audio --report qa/video-validation.json
```

The script checks streams, decodability, frame rate, duration, and reports detected black, freeze, and silence intervals when FFmpeg supports the filters. Treat detections as review leads: a mathematically intentional static hold or black background can be valid, while a subtitle overlap will not be detected automatically.

For visual evidence, run:

```bash
python scripts/make_contact_sheet.py outputs/final.mp4 --interval 20 --output qa/contact-sheet.png --frames-dir qa/frames
```

Open the generated frame files around dense scenes and transitions at original resolution. A contact sheet can reveal where to look, but its reduced scale can hide collisions.

For multi-scene narration, assemble the master from an explicit timeline:

```bash
python scripts/assemble_audio.py audio/timeline.json --output audio/master.wav
```

For release identity, run:

```bash
python scripts/verify_release.py outputs/final.mp4 \
  --source scenes/main.py --source subtitles/final.srt \
  --source audio/timeline.json --source finish_video.py \
  --report qa/release.json
```
