# Direct Visual Analysis Workflow

Use this reference when the user asks for an edit that depends on understanding the story, selecting the strongest moments, matching B-roll to speech, identifying subjects/actions, or judging visual quality.

## Goal

Understand what is actually visible in the clips, not only what Resolve metadata or the audio transcript says. Combine direct frame analysis with transcript, duration, audio quality, and user intent before building the final timeline.

## Workflow

1. Import or locate all source clips in Resolve.
2. Collect technical metadata: filename, duration, frame rate, resolution, orientation, audio tracks, and creation/order hints.
3. Run Resolve AI where useful:
   - `AnalyzeForIntellisearch()` for searchable people/objects.
   - `TranscribeAudio()` for spoken content.
   - `PerformAudioClassification()` for audio categories.
   - `SmartReframe()` only after target aspect ratio is known.
4. Export representative frames for direct visual inspection:
   - sample the first usable frame, middle frame, last usable frame, and additional frames around transcript/topic changes;
   - for long clips, sample every 5-15 seconds or at scene/shot-change intervals;
   - for action-heavy clips, sample more densely around movement peaks.
5. Inspect sampled frames or contact sheets with AI vision. When `OPENROUTER_API_KEY` is available and the user consents to external analysis, run the OpenRouter pass from `cost-controlled-openrouter-analysis.md`; for story-driven edits this is the default AI perception pass, not a decorative extra.
6. Create a scene map before editing, then write the beat sheet from that map plus transcript/audio notes.

## OpenRouter Perception Pass

Use `scripts/analyze_openrouter_media.py` after frame/contact-sheet generation:

```powershell
python scripts/analyze_openrouter_media.py C:\work\shot_audit\contact_sheet.jpg --brief "restaurant Instagram ad" --platform instagram_reel --duration 40s --allow-external --output-json C:\work\scene_map.openrouter.json
```

Use sampled frames/contact sheets first because they are cheaper, easier to cache, and usually enough for story comprehension. Use direct video upload only for short clips where motion timing, gesture, dance, camera move, or physical continuity cannot be inferred from stills; pass `--allow-video-upload` and choose a video-capable model from the live OpenRouter catalog.

The analysis must answer the director questions:

- What does a viewer understand in the first seconds?
- Which shots feel like hook, proof, transition, reaction, payoff, or CTA?
- Which moments have human emotion, product appetite, location value, or cinematic texture?
- Which clips should be rejected, hidden with B-roll, stabilized, color-corrected, reframed, or used audio-only?
- What placeholders are needed for generated AI insert shots?

## Scene Map Fields

For each clip or segment, record:

- `clip`: source file or media pool item name.
- `time_range`: approximate in/out or sampled timestamps.
- `visible_subjects`: people, objects, products, locations, text on screen.
- `action`: what is happening visually.
- `shot_type`: establishing, wide, medium, close-up, detail, screen recording, handheld, talking head, B-roll.
- `emotion_or_energy`: calm, tense, funny, instructional, chaotic, polished, awkward, etc.
- `visual_quality`: exposure, focus, shake, motion blur, composition, color cast.
- `audio_summary`: key spoken content or sound.
- `narrative_role`: hook, context, explanation, evidence, transition, reaction, payoff, outro, cutaway.
- `edit_decision`: keep, trim, use as B-roll, use audio only, use video only, reject, needs cleanup.

## How To Use The Scene Map

- Build story order from narrative role, not from filename order alone.
- Use transcript to identify meaning; use frame analysis to identify proof, emotion, action, and B-roll.
- Prefer visually clear clips for hooks, transitions, and explanatory moments.
- Use close-ups/details to emphasize important words from the transcript.
- Cut or hide weak visuals with B-roll when the audio is valuable.
- Use stabilization, motion deblur, color correction, or reframing only when they improve story clarity.
- If the visual content contradicts the spoken content, flag it and choose whether to use it as contrast, cutaway, or discard.

## Practical Sampling Notes

- Prefer stills/contact sheets for understanding; use short proxies only when motion is essential.
- Keep frame exports in a temporary workspace folder and do not include them in final deliverables unless the user asks.
- Use absolute paths and stable filenames such as `clipname_0005s.jpg`.
- If direct vision tools are unavailable, still generate contact sheets for human review and make conservative edit decisions from transcript plus metadata.
- For budget control, analyze contact sheets first, then send individual frames only for ambiguous or high-value moments.
- Cache OpenRouter scene maps by source hash, prompt version, and model so repeated edits do not re-spend tokens unnecessarily.
