# V2 gate procedures

## Contents

1. G0 Premise
2. G1 Rule bible
3. G2 Master assets
4. G3 Dynamic storyboard
5. G4 Risk prototypes
6. G5 Production cards
7. G6 Batch production
8. G7 Rough cut
9. G8 Finishing
10. G9 Delivery
11. Cross-gate change control

## G0 Premise

**Purpose:** decide what the film is about before designing spectacle.

**Inputs:** initial idea, target duration/platform, audience, available tools, budget/time constraints.

**Procedure:**

1. Write a one-sentence human premise in the form: `A person with X need confronts Y and changes/chooses Z`.
2. Write the audience promise: what the viewer should understand, feel, and want at the end.
3. Lock 3–8 character invariants. Include identity, sensory or physical condition, motivation, behavior vocabulary, and prohibited portrayal.
4. Choose the ending before full shot design. State what setup it pays off.
5. List spectacle ideas and delete or demote any that do not serve the premise.
6. Establish practical limits: duration, aspect ratio, language, dialogue budget, content restrictions, model/tool constraints.

**Valid approaches:** logline workshop; three-ending comparison; theme-question method; character-want/need method; 30/60/90-second beat sheet.

**Required artifacts:** project brief; one-sentence premise; invariant registry; audience promise; selected ending; constraints list; decision log.

**Pass when:** every major beat and planned visual can be traced to the premise; the ending resolves the central promise; no later artifact may reinterpret a locked character fact.

**Common failure:** writing “blind character” only in the synopsis but not in the invariant registry. This allows later prompts to make the character visually track screens or eye contact.

## G1 Rule bible

**Purpose:** define one coherent audiovisual grammar for the film.

**Inputs:** passed G0.

**Procedure:**

1. Lock aspect ratio, frame rate intent, realism/stylization, lens range, camera movement limits, depth of field, palette, contrast, texture, weather, and time of day.
2. Define scene geometry and camera axes. Draw a blocking diagram when two or more recurring characters or spaces interact.
3. Define how each sense, memory, dream, data layer, or emotional state appears and sounds.
4. Separate diegetic sound, score, dialogue, inner voice, UI sound, and silence.
5. Define text policy: model-generated text, subtitle handling, screen UI, titles, logos, and when post-production must replace them.
6. List prohibited effects and clichés.
7. Create a rule-conflict test: when two rules compete, state which has priority.

**Valid approaches:** style bible; reference-board plus written rules; color script; camera grammar sheet; sound-image mapping table; negative-prompt library.

**Required artifacts:** visual style bible; sound bible; spatial/axis diagram; sensory mapping table; prohibited-elements list; reference board.

**Pass when:** the same perceptual event always uses the same visual and sonic language; an unfamiliar artist can classify a proposed shot as valid or invalid.

## G2 Master assets

**Purpose:** create stable sources from which all shots inherit identity and geometry.

**Inputs:** passed G0–G1.

**Procedure:**

1. Build character lock sheets: neutral front/three-quarter/profile, expressions, full body, proportions, hair, skin, clothing, accessories, assistive devices, and forbidden deviations.
2. Build costume and prop sheets with scale, material, color, worn state, grip/contact points, and owner.
3. Build clean environment masters without characters; add wide, medium, and detail views.
4. Build cast-blocking versions showing exact positions, eyelines or sound-facing directions, camera axis, and screen direction.
5. Build recurring device/UI masters without relying on generated text.
6. Assign asset IDs, versions, hashes or filenames, and approved/rejected status.
7. Run cross-asset compatibility checks: character scale in scene, hand-prop interaction, costume against lighting, recurring geometry across views.

**Valid approaches:** generated lock sheets; photobash; 3D blocking; reference photography; orthographic diagrams; clean plate plus layered variants.

**Required artifacts:** asset index; character lock sheets; costume/prop sheets; environment clean masters; blocking masters; approved reference package; version/checksum record.

**Pass when:** face, age, costume, assistive device, prop ownership, layout, axis, and key geometry can be inherited across shots.

**Rule:** continue refining static assets until stable. Do not ask video generation to solve unresolved design.

## G3 Dynamic storyboard

**Purpose:** prove the story, pacing, continuity, and sound before expensive generation.

**Inputs:** passed G0–G2.

**Procedure:**

1. Build a full-film timeline with shot IDs, duration, narrative function, visual event, sound event, dialogue, transition, and asset dependencies.
2. Create one keyframe for each major beat.
3. Create 3×3 micro-storyboards for shots containing performance, camera movement, transition, or state change.
4. Mark the exact first and last frame of every planned video segment.
5. Build a rough animatic with stills, camera moves, temporary dialogue, ambience, and silence.
6. Read dialogue aloud at performance speed. Add reaction and breathing time; split when the natural reading does not fit.
7. Review without explanatory notes. A viewer should follow goal → event → result → aftertaste.

**Valid approaches:** still animatic; nine-grid storyboard; hand sketches; generated keyframes; low-resolution video prototypes; audio-first edit.

**Required artifacts:** master timeline; shot list; keyframes; nine-grid boards where needed; animatic; dialogue timing sheet; rough sound track; continuity map.

**Pass when:** the story works without final VFX, subtitles, or verbal explanation; dialogue fits; cuts preserve geography and emotion.

## G4 Risk prototypes

**Purpose:** discover technical impossibilities before multiplying them.

**Inputs:** passed G3.

**Procedure:**

1. Rank shots by risk: identity close-up, hand-object contact, long dialogue, complex motion, FPV, matching transition, multi-character blocking, exact geometry, state transformation.
2. Select 5–8 shots covering different risk classes, not merely the prettiest shots.
3. Define a measurable pass test for each prototype.
4. Generate small batches while changing one variable at a time.
5. Compare outputs in a contact sheet and record failure patterns.
6. Choose one of four responses: accept route; change model/tool; simplify blocking; redesign the shot.

**Valid approaches:** low-resolution trials; shortened clips; first/last-frame interpolation; model A/B; silent performance test; separate plate and compositing test.

**Required artifacts:** risk register; prototype prompts/settings; output variants; comparison sheet; pass/fail notes; approved technical route.

**Pass when:** hero shot, transition, character close-up, dialogue/performance, and the hardest continuity case each have a reproducible route.

## G5 Production cards

**Purpose:** turn direction into bounded, reproducible generation tasks.

**Inputs:** passed prototype for the relevant shot class.

**Procedure:**

1. Add a global lock block: asset IDs, identity facts, style, lens/camera rules, scene geometry, text policy, sound-facing behavior, and prohibitions.
2. Add only shot variables: duration, start state, primary action, camera action, end state, performance, sound cue, and transition.
3. Attach first-frame and last-frame references where supported.
4. Keep one primary action and one camera intention per generated clip.
5. Separate dialogue content from visual generation if lip-sync reliability is insufficient.
6. Add a positive acceptance list and negative failure list.
7. Assign filename, version pattern, dependencies, and owner/status fields.

**Valid approaches:** image-to-video; first/last-frame video; text-to-video with locked references; separate character/background plates; programmatic camera move; post-composited UI/graphics.

**Required artifacts:** one production card per shot; prompt and negative constraints; reference links/IDs; first/last frames; acceptance checklist; version naming plan.

**Pass when:** another operator can generate the shot without asking what happens, what must remain fixed, or how success is judged.

## G6 Batch production

**Purpose:** produce variants while preserving selection logic and provenance.

**Inputs:** passed G5 cards and relevant G4 route.

**Procedure:**

1. Generate high-risk approved shots first, then adjacent shots, then low-risk coverage.
2. Limit each batch to a defined hypothesis; avoid random prompt rewrites.
3. Record tool/model, settings, seed when available, source assets, prompt version, output version, duration, and cost/time.
4. Review each take for story accuracy, identity, performance, geometry, camera, artifacts, sound suitability, and editability.
5. Mark `selected`, `backup`, `rejected`, or `post_fix`.
6. Keep exactly one current primary version per shot.
7. Build contact sheets and update the issue log after each batch.

**Valid approaches:** human review; scorecard; pairwise A/B; blind review; automated file/duration/resolution checks followed by human judgment.

**Required artifacts:** generated clips; production ledger; contact sheets; issue log; selection decisions; cost/time statistics.

**Pass when:** every planned shot has one named primary version, upstream references are traceable, and remaining defects are explicitly assigned to regeneration or post.

## G7 Rough cut

**Purpose:** validate the film as a complete experience.

**Inputs:** selected G6 shots.

**Procedure:**

1. Assemble picture-lock V0 in story order.
2. Add rough dialogue, ambience, score placeholders, sound perspective, and intentional silence.
3. Export a full-film contact sheet and shot-duration report.
4. Review three passes separately: comprehension, emotion, and continuity.
5. Check goal → event → result → aftertaste; setup/payoff; entrance/exit direction; dialogue breathing room; transition motivation.
6. Record only defects observable in the cut, not hypothetical refinements.
7. If a story beat is missing, return to G3; do not cover the gap with captions.

**Valid approaches:** silent cut first; audio-only review; small audience review; timecoded annotation; comparison against animatic.

**Required artifacts:** rough cut/picture-lock V0; timeline export; full-film contact sheet; rough sound mix; timecoded review notes; pickup list.

**Pass when:** a viewer understands the story and emotional movement without production notes, and every pickup has a clear upstream owner.

## G8 Finishing

**Purpose:** polish without changing the story’s rules.

**Inputs:** approved G7 cut.

**Procedure:**

1. Finalize dialogue edit, ADR/lip sync if needed, ambience, Foley, score, sound perspective, and loudness.
2. Add exact UI, typography, subtitles, titles, logos, and screen graphics in post.
3. Repair approved VFX, transitions, masks, cleanup, stabilization, retiming, and compositing.
4. Match color, exposure, grain, sharpness, and motion cadence across shots.
5. Run a character-and-world invariant pass separately from a technical artifact pass.
6. Recheck accessibility representation and prohibited portrayals.
7. Freeze picture only after all narrative changes stop.

**Valid approaches:** NLE finishing; compositing; programmatic graphics; voice replacement; sound-design session; color-managed grade.

**Required artifacts:** final picture lock; dialogue and sound stems; subtitle/title files; VFX/UI masters; color master; continuity checklist; fix log.

**Pass when:** no character invariant, sensory rule, spatial rule, or cross-shot continuity rule is violated; remaining defects are below the delivery threshold.

## G9 Delivery

**Purpose:** make the work reproducible, defensible, and ready to publish or submit.

**Inputs:** passed G8.

**Procedure:**

1. Export required masters and review files.
2. Verify duration, dimensions, frame rate, codec, audio channels, loudness, subtitles, title spelling, black frames, and playback.
3. Archive asset index, prompts, tool/model versions, AI-use disclosure, representative iterations, and final project manifest.
4. Record music, voice, font, image, footage, and model-use rights.
5. Create a human-readable creation statement and material list.
6. Calculate production statistics: shots planned/generated/selected, retries, time, cost, and defect categories.
7. Preserve checksums or immutable filenames for submitted masters.

**Valid approaches:** platform delivery checklist; festival/contest package; client handoff; archival package; public release package.

**Required artifacts:** master video; review copy; captions; poster/thumbnail if required; creation statement; asset/material list; rights record; tool record; manifest; checksum list.

**Pass when:** every required file is present and verified, rights and tool provenance are documented, and no unreviewed export can be mistaken for the master.

## Cross-gate change control

For every material change, log: date, request, reason, affected invariant, source gate, downstream artifacts, owner, decision, and revalidation status.

Use these impact rules:

- G0 change invalidates G1–G9.
- G1 change invalidates G2–G9 where the rule applies.
- G2 change invalidates dependent G3–G9 shots.
- G3 change invalidates affected G4–G9 shots.
- G4 route change invalidates affected G5–G9 shots.
- G5 change invalidates affected G6–G9 outputs.
- G6 selection change invalidates affected G7–G9 edits.
- G7 timing change requires G8 audio, VFX, subtitle, and continuity recheck.
- G8 export-setting-only change requires G9 verification.

