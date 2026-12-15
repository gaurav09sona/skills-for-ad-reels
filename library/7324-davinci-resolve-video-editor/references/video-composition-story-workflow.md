# Video Composition And Story Workflow

Read this before making or revising an ad, reel, YouTube edit, cinematic montage, restaurant/promo video, music-led edit, or any timeline where the user is judging whether the video feels good rather than whether the file merely renders.

## Principle

A timeline is not the plan. Build the edit from a creative thesis, a shot map, and a beat sheet. Automation should execute the editorial idea, not replace it.

## 1. Creative Brief

Write a short brief before touching the timeline:

- Purpose: ad, reel, brand piece, tutorial, cinematic recap, trailer, testimonial, YouTube intro, etc.
- Viewer: who should care and what they already know.
- Promise: the single idea the viewer should remember.
- Emotion: appetite, luxury, trust, urgency, wonder, intimacy, humor, relief, authority, etc.
- Platform behavior: hook speed, safe areas, aspect ratio, caption style, expected sound-on/sound-off use.
- Brand truth: what must feel authentic, premium, local, handmade, fast, friendly, expert, romantic, or exclusive.
- CTA: what action or thought should happen at the end.

If the brief cannot be written clearly, stop and infer or ask before building.

## 2. Shot Audit

Before choosing clips, create a shot map from sampled frames and/or direct visual analysis. For each usable moment record:

- source path and exact time range;
- visible subject and action;
- shot type: wide, medium, close-up, macro, POV, exterior, reaction, product, environment, transition;
- emotional value: curiosity, appetite, beauty, credibility, energy, intimacy, release;
- motion: push, pan, handheld, static, reveal, bite, gesture, look, pour, serve;
- technical issues: black frames, blur, exposure, focus, crop, awkward expression, noise, duplicate angle;
- narrative role: hook, setup, proof, sensory detail, transition, payoff, CTA.

Prefer moments with a clear human action, eye direction, food/product detail, or environmental proof. Do not use a clip only because it exists.

When there are many clips, run `scripts/create_shot_audit_sheet.py <media_dir> --output-dir <audit_dir>` first. Fill the generated CSV after inspecting the contact sheet, then use that CSV as the source of truth for the beat sheet.

## 3. Beat Sheet

For short social ads, plan time as beats before editing. Example 40-second structure:

- 0-3s: hook with the strongest human/product/location image, no setup delay.
- 3-7s: premise or first sensory promise.
- 7-15s: proof or first transformation.
- 15-25s: variation, escalation, or emotional middle.
- 25-34s: return to the real place/product/person; make the offer concrete.
- 34-40s: brand lockup and CTA.

For the "bite becomes a journey" pattern:

- real bite or reaction;
- flash/AI memory of place;
- return to the table with changed emotion;
- new bite with a different Italian city, flavor, or mood;
- exterior/location proof so the viewer knows where to go;
- CTA with brand and place.

Each beat needs one job. If a shot cannot be assigned a job, remove it.

## 4. Audio-Led Structure

Decide whether the cut is driven by voice, music, natural sound, or visual rhythm:

- Voice-led: write narration first, then place visuals that prove each line. Music stays below speech.
- Music-led: choose or generate music before final cut; map hook, lift, drop, pause, and outro.
- Natural-sound-led: preserve bites, pours, kitchen sounds, crowd, location ambience, and use music lightly.
- Hybrid: use voice for the promise, music for energy, and natural sound for credibility.

Never call a music bed finished until it has been auditioned against the voice. If AI music is unavailable, mark it as temporary and do not imply it is final.

## 5. Visual Style

Choose one style before applying effects:

- Cinematic restaurant: warm highlights, controlled contrast, elegant motion, clean typography, close food detail, short city-memory inserts.
- Instagram reel: faster hook, bolder captions, fewer lingering shots, strong face/product alternation.
- YouTube ad: slightly clearer exposition, less compressed pacing, stronger brand/CTA hold.
- Luxury/travel: wider environment, slower pacing, more atmosphere, fewer loud captions.

Do not let placeholders, template cards, or captions carry the concept. They can guide the edit, but the final should use actual imagery or clearly marked replacement slots.

## 6. Rough-Cut Critique

After rendering a rough cut, answer these before polishing:

- Would the first 2 seconds stop someone scrolling?
- Is the subject/brand visible before the viewer loses patience?
- Does the viewer understand what is being sold and where?
- Are the best shots present, or did the timeline use convenient but weaker clips?
- Does the edit develop, or does it repeat the same visual idea?
- Are AI inserts emotionally useful, or just explanatory cards?
- Does the voice-over match the visible person, language, and pacing?
- Does the music feel intentional, licensed/usable, and below dialogue?
- Are captions attractive but not hiding weak video?
- Does the CTA feel earned?

If the answer to any core question is no, revise the cut before doing codec, loudness, or subtitle polish.

## 7. Revision Strategy

Prioritize fixes in this order:

1. Replace weak or black/empty shots with stronger visual moments.
2. Simplify the idea if the viewer cannot understand it quickly.
3. Tighten the first 3 seconds.
4. Rebuild beat timing around action and audio, not arbitrary equal durations.
5. Replace placeholder visuals with generated or sourced imagery.
6. Rework voice-over and music as a pair.
7. Polish color, captions, transitions, and export.

## 8. Deliverable Notes

When reporting a render, separate:

- technically valid;
- rough cut;
- creative draft;
- final candidate;
- blocked by missing assets, AI clips, music rights, voice, or brand materials.

Be candid. A technically valid rough cut is not "ready" if the composition is weak.
