# Inspect the finished picture

Use this for original animation, live action, composites and generated footage in any style. The brief defines the intended physics and visual language. A held drawing or impossible transformation may be a deliberate choice. Do not import a style from the examples.

## Verify suspected artifacts before deciding

Measure a disputed feature in source pixels before reporting it, including concerns you found yourself. A plausible name for an artifact is not evidence. Keep the initial impression intact while testing the following alternatives.

* For an apparent protrusion, track the exposed tip, the moving contour and a stationary background landmark in the same coordinates. Inspect the frame where the two separate, the return and the whole original silhouette. If the tip stays registered to the background while the contour travels over it, the changing visible length is an occlusion. Do not ask for removal on that evidence. Only confirm a silhouette defect when the feature follows the subject and violates its established design. If neither motion model fits, inspect more frames.
* For a suspected facial snap, compare the pose relative to the head on consecutive decoded frames. Trace the mouth opening or corner displacement, eye and jaw before and after the claimed frame. Compare the largest step near the event with the normal steps in the same motion. Whole-pixel rounding or a gradual change in smile curvature is insufficient. Inspect the entire return from the gesture. A deliberate held drawing or motivated cut can change the sampling. Require an actual discontinuity inconsistent with the performance.
* Track every other reported symptom independently. Time passing permits aging, but by itself authorizes neither a costume change nor a rebuilt landscape. Test whether a new landmark forms inside visible space. Trace each item against its support and compare its exposure against the adjacent surface during the darkest passage. Do not excuse missing contact or unchanged brightness because the overall image is stylized.

### Submit directly from the inspection packet

Use the axes expression for a suspected snap and occlusion for an apparent protrusion. Keep category expression or occlusion for scoring. For those two axes add measure to the edited check. The format below illustrates a dark feature. Choose your own ranges and native coordinates from the actual source. Never assume the example matches footage.

```json
{"start":40,"end":52,
 "feature":{"roi":[40,30,60,24],"low":[0,0,0],"high":[70,70,70],"edge":"bottom"},
 "anchor":{"roi":[40,30,60,24],"low":[0,0,0],"high":[70,70,70],"edge":"top"},
 "background":{"roi":[10,10,20,40],"low":[0,0,0],"high":[70,70,70],"edge":"top"}}
```

Each ROI is [x,y,width,height] in native pixels. Low and high bound inclusive RGB values. Edges are top, bottom, left, right, height or width. For mouth height, measure bottom and top on the same isolated mouth component. For overlap use the tip, the moving outline and a stationary edge along the same axis, choosing a range with all three visible. Include at least seven consecutive frames, three neighbors either side for expression and one each side for occlusion where available, and enough travel to distinguish the layers. Verify masks visually. Keep the entire connected facial feature inside its box with a margin on every side. Exclude the jaw, eyes, shadows and background from mouth measurements. Inspect the printed relative pixel steps before submitting. When the appearance time is offset, inspect a wider range. If the feature cannot be isolated leave the claim pending. Motion checks send scalar measurements, never source pixels.

```sh
uv run --offline scripts/recheck-picture.py SOURCE.mp4 verification.json REQUEST.json --brief "exact brief" --submit EDITED.json
```

Edit a copy of draft.json. Preserve receipt keys and source fields. For intentional decisions set intent explicitly to the exact phrase. The tool can recover a single exact quoted phrase from evidence. Leave unresolved decisions blank. Send REQUEST.json unchanged to cinematic_scene, inspect returned findings[].motion and retain the submitted file. When using film history use the declared reason and check the axis and interval. A measurement conflict means inspect. Keep your separate concerns in the review history even if neither model mentioned them. Do not force a pass or repair to match any reviewer.

## Adjudicate each claim

Freeze the independent pass before opening model reports. Keep the original brief and both receipts unchanged. A report is a lead. Neither a vote nor an imagined explanation resolves it. In verify_picture, inspect means gather evidence, repair means a demonstrated defect, clear means this comparison passed. A separate playback and sound review still applies.

Run `uv run scripts/recheck-picture.py SOURCE.mp4 verification.json NEW_DIR --brief "exact brief"` on the constant-rate candidate. Read each claim sheet and the numbered native PNGs. Compare a wider interval and endpoints too. Identify the earliest actual change, which can precede the reported second. Check each distinct symptom separately.

- Track a changed feature against a stationary neighbor and a second landmark through intermediate frames. For a camera reveal, demonstrate an edge crossing, an occluder moving away or consistent parallax. If scenery materializes in previously visible space while adjacent landmarks persist, confirm geography. A timing or season change doesn't authorize rebuilding the set.
- Compare a wearable's contact, overlap, relative scale and orientation during movement. During the darkest interval compare its local illumination against the surface beside it. Record attachment and light independently of identity and wardrobe.
- For a directed cut or color transition quote the brief. Check action phase and screen direction across a cut, stable objects and continuous color progression during a grade. A tighter crop can omit body parts. Require evidence of a broken action, unintended clipping of the focal point or an independently changing silhouette before flagging it.
- For alleged pops, protrusions and expression resets, inspect consecutive frames and the neutral pose on both sides. Distinguish a recurring design detail from an appearing object, a simplified animated pose from an unmotivated jump. Specify what actually breaks. Do not penalize a deliberate style or invent a problem to agree with a model.

Add the completed draft as verification.adjudication. Use the candidate hash, fps and original shot intent or film direction as brief. For each providerRequestId and zero-based defect index name the axis (identity, wardrobe, attachment, lighting, geography, camera, expression, occlusion or other), subject, distinct reference, and evidence explaining their relationship. Fill subject and reference observations at each sampled frame, including the reported frame and both available neighbors. Use decision confirmed for an observed violation, disproved for direct counterevidence, intentional for a demonstrated directed change with intent quoting the exact brief phrase. In film history use the predeclared intendedChanges reason on that axis and frame interval. Never retrofit intent. Omit unresolved checks and leave the case at inspect. Omit adjudication when no checks exist. Preserve the raw reports, append the rechecked event, and verify the open list. A confirmed defect requires a new candidate and targeted verification. Missing, uncertain or mismatched receipts still block clearance.

## First viewing

Watch the actual export at normal speed before reading previous opinions, the intended emotion or the answer key. Write down what happened, where your attention went, what you felt, what was confusing and the moment you wanted to skip. State how much you saw and heard. Never describe stills as playback. Save this first impression before reading the brief. Then get the existing history, compare the brief to the film, and mark conflicting objectives explicitly.

## Preserve first impressions

Freeze timestamped quotes before reading the brief or reviews. Split simultaneous symptoms. Never discard a concern because a later pass suggests a plausible story. Inspect the same pixels before, during and after it. Use unverified if ambiguous. Run `uv run --offline scripts/inspect-picture.py INPUT.mp4 OUTPUT` with the default cache when offline. Inspect its images. Report incomplete coverage if tooling fails. Compare actual waveform onset, audible event and visible contact on every clip with sound. Sampled frames cannot certify playback.

Open endpoints.jpg for each shot separately. Read the left frame and list the items actually visible. Read the right frame independently, then compare both inventories item by item. Record the actual entry and exit facts in each row. Use integer frame arrays from compile, never a range string. If a mismatch appears, find the earliest changed frame. If a landmark enters frame, check whether camera movement reveals it or it forms in previously visible space. During the darkest interval compare a small crop of each item with the adjacent surface. A broad style match cannot clear a local mismatch.

For each shot compare entry, cues, midpoint, exit and dense windows around changes. Inspect the darkest and fastest intervals. Judge six axes independently.

- **identity** — Trace facial landmarks and proportions through scripted aging.
- **wardrobe** — Inventory wearables at entry and exit. Trace appearance or disappearance to a visible action or explicit direction. Elapsed time alone cannot explain arbitrary costume changes.
- **attachment** — Check contact, angle, sliding and occlusion at native size. A pasted object can be off-model and physically detached. Record both.
- **lighting** — Compare every object's light and shadow with its immediate support through exposure changes. Look for a layer staying bright or changing late.
- **geography** — Track two stationary background landmarks, their spacing and horizon through the middle of transformations. Allow parallax. A stable foreground can hide a reconstructed set.
- **camera** — Map reframing to the gesture it reveals. Distinguish motivated changes in scale from momentary displacement or exposed edges.

Read the brief before judging. A requested punch-in and return to the master are one motivated edit. Accept when the gesture reads. A seasonal shift can include sky, ground and reflected light. Allow a held reaction. Preferences about duration or color are not defects. Identify the violated constraint. Check other invariants independently.

For staged shots bind renderedSha256 to the rendered shot while retaining the editable scene. Other routes use media.sha256. Advance the film revision when binding new bytes.

1. Use first-look.jpg and first-look.json from the inspector before reading technical scores. Keep one source per sheet. Check the visible case label and hash on every tile against the original. Never infer identity from grid position. First append `{shot,sourceSha256,playback,impressions:[{axis,frame,evidence}]}` with an empty list if clear. Use the six axes or other. Record tentative concerns. Get the sequence without reading prior opinions until notes are frozen.
2. Append technical observations plus six continuity rows `{axis,frames,evidence,decision}` using keep, revise, unverified or absent. Explain absence. Cover planned frames. Declare shot.intendedChanges entries `{axis,start,end,reason}` from the brief. Cite the exact reason as intentionalChange on the row. To disprove a first impression on unchanged bytes include `dismissals:[{id,frames,evidence}]` with direct before/during/after evidence. Permission for a change alone cannot clear it.
3. For each unresolved repair copy open[].target unchanged into plan_verification with focus repair and compare failed bytes to the replacement. Run independent Neon and Gemini Flash under spending authority. Retain returned targetId and both decisions. Append one comparison per finding using resolves:[id]. Save dissent without resolves. A broad pass cannot clear a specific defect. Re-read deliveryReady after full export review.

## Plan the checks

Use the host cinematic scene tool with action `compile`. Keep a stable film.id across revisions, agents and hosts. Advance revision when editing the film. Work on a candidate manifest before changing a selected take. Follow appearancePlan and every relationshipPlan check. For existing footage, identify people, props and landmarks from the actual image even if the scene lacks actor metadata. Add the important relationships to shots before rendering. Record the intended exception and the evidence for it.

Example of a shot relationship in the film JSON

```json
{"id":"fastener","subject":"brooch","target":"lapel","relation":"attached","expected":"Follows shoulder angle and light without a gap","allowed":["wind flex"],"start":0,"end":167,"region":[0.04,0.05,0.43,0.33],"contactPoints":[0.25,0.16,0.25,0.19]}
```

Frames are zero-based within the shot. Regions use normalized left, top, width, height. Contact points are two normalized x,y locations on the first inspected frame. Use observed coordinates. Multiple points moving together can both drift off the subject. Look at the native crop when tracking is lost, the angle changes, an object becomes occluded, or the score jumps. Re-anchor after occlusion.

## Evidence before judgment

Run `produce.py` with `--inspect` for the full cut, or use these local commands from the skill folder. Use a new directory for changed media or a different inspection. No network analysis or generation is performed. uv installs the declared Python dependencies in an isolated environment.

```sh
uv run scripts/inspect-picture.py film.mp4 audit --film review.json
uv run scripts/inspect-picture.py shot.mp4 contact --operation inspect_contact --contact 32 .25 .16 .25 .19
uv run scripts/inspect-picture.py shot.mp4 details --region .1 .1 .4 .3 --original prior.mp4
uv run scripts/inspect-picture.py film.mp4 edits --operation inspect_seam --seam 144
```

Watch index.html. Open details after the blind pass. Play each changed shot at speed, then inspect all regions at quarter speed. Inspect the maximum motion, change and stability windows, adjacent cut frames and both handles. Watch low-motion sections too. Background alignment estimates, feature tracks and rectangular crops are aids. A low score never certifies quality. Inspect the full frame as well as details. Use inspection.json to locate source frames. The region and contact loops are silent. Cue buttons seek the full export with audio. `--guides camera.json` uses projected bones from Blender passes.py or equivalent Three.js normalized screen-space segments, in frame order at the exact same fps. Supply `--mask object.mp4` for an aligned black/white segmentation video. The tool follows the visible bounding box, records disappearance and emits a padded crop. Use the masks, depth and normals to locate edge and visibility problems, then confirm against the actual rendered pixels. A rig alone cannot prove the final output.

## Separate passes

1. **Audience.** Preserve the first impression. Can someone unfamiliar with the brief explain the cause, action and result?
2. **Direction.** Identify the job of each shot, its focal point, gaze, geography and contribution. Compare what appears on screen with what the brief requested. Point to the missing evidence.
3. **Edit.** Compare the outgoing and incoming frame, including the underlying picture without graphics. Identify new information, eye movement and emotional change. If two near-identical beats repeat, change distance, angle, subject or reaction, or remove one. Justify deliberate matches. Check narration against the image before, during and after each cue.
4. **Animation.** Trace anticipation, center of mass, planted feet, weight transfer, acceleration and follow-through. Inspect contact at the frame before touch, touch, hold and release. Check hands, face and silhouette in motion.
5. **Continuity.** Track identity, wardrobe, props, anatomy and landmarks. Check visibility through turns and occlusion, apparent size relative to stable features and return after a cut. Separate a motivated time jump from an unexplained reconstruction.
6. **Composite.** Inspect relative motion, sliding, matte edges, light direction, exposure, shadows, texture flicker, intersections and depth ordering. A present object can still be detached. Stop treating a repair as complete when it introduces a new defect.
7. **Finish.** Watch the actual file with its intended mix at playback size. Check captions, safe areas, export shape, original VO, impact timing and tail. For each cue state what you heard and what visibly changed at that moment. Cue tones or text alignment alone cannot establish audible sync. If intentional silence is unclear use unverified.

## Choose a repair

- Attachment or contact slips → fix the parent transform, constraint, track, occlusion and light together. For generated action, correct both hero frames or shorten the movement around a controlled contact pose.
- Environment or identity drifts → register the two endpoint frames, preserve the same background plate or character source and simplify simultaneous changes. Rebuild a moving camera using depth or 3D when a flat patch cannot hold.
- Staging or timing fails → return to blocking, choose exact motion-reference conditioning, author locally, or make a motivated cutaway. A transition cannot repair a persistent mismatch.
- Repeated failures → isolate the difficult component, change production technique, preserve usable originals and reconcile cost before retrying. Do not repeat a failed generation on autopilot.
- A dissenting report → inspect its exact timestamp and adjacent frames. State which claims the image supports. Uncertainty stays open. Preserve the failed proof. Never repeatedly submit identical media in search of a passing vote.

## Record and resume

Use the connected host prefix `adcut_` or `themes_` on the following tools. Read access cannot save a finding. Use a local sidecar when a host is unavailable. Obtain authorization for private transfers, writes and spending.

- `cinematic_review_get` with {film} returns sequence, open findings, missingShots, recheck, exportSha256 and deliveryReady. Read before modifying a previous cut and after saving. Do not reuse another project's film ID.
- `cinematic_scene` with action plan_verification and inspection.focus audience or technical builds two neutral requests. Run these separately on the whole cut and changed generated shots within the authorized cap. Use clean blocking or a previous take for the left side. Never manufacture a baseline. Preserve reports and IDs. For an identified defect use focus repair and copy inspection.target including targetId from the open finding. Give neither reviewer the other's conclusions. The crop helps diagnose. Use exact shot or export bytes to certify.
- `cinematic_review_record` takes {film, expectedSequence, event}. Record failures immediately, including unresolved replacements, even with incomplete observations. For a shot event include shot, playback, observations, seams and verification. Each observation has id from relationshipPlan, frames covering every planned frame, evidence of the physical relationship and decision keep, revise or unverified. Supply repair when revising. For each adjacent cut include {neighbor, evidence, decision}. Use verification {proof,reports} for generated shots. Preserve independent negative reports. For a repair, add resolves with one finding ID. Compare the actual failed bytes against the new media. Each distinct failed baseline needs its own comparison. Inspect all changed neighbors. Never overwrite the canonical cut to test a candidate.
- After shots clear, append a separate event with the existing review object, verification for the full export, passes {audience,direction,edit,animation,continuity,composite,finish} as short evidence strings, and sound. For checked sound supply {mode:"checked",sourceSha256,evidence,cues:[{shot,frame,heard,visible,aligned}]}. Bind the original soundtrack hash when present or the reviewed export hash for embedded audio. Match every planned cue. Otherwise use silent with evidence for intentionally silent work or unverified for missing audio evidence.
- Read back `cinematic_review_get`. Require deliveryReady and an exact export hash match. A passing export cannot close a failed shot. A read-only cinematic_scene review is advisory. A server record preserves submitted evidence and does not authenticate provider claims. On a conflict re-read the sequence. Never discard another reviewer's work.

For portability export history with after:0, then follow next until null. Concatenate the returned history arrays as picture-history.json beside review.json. Transfer privately. Append unchanged rows on the destination using {film, expectedSequence, history} with matching prior digest and sequence. Compare heads on both hosts. Stop on divergent histories.

From a checkout containing @adcut/video-style-contract, run the following with absolute script paths. The record input contains expectedSequence and event. Import expects an array. Export prints one host request per offset. The archive includes the sidecar in Choreography.json. Extract checks the archive media, history and revision before restoring.

```sh
bun scripts/review-history.ts get film.json picture-history.json
bun scripts/review-history.ts record film.json picture-history.json event.json
bun scripts/review-history.ts export film.json picture-history.json 0
bun scripts/review-history.ts import film.json picture-history.json rows.json
bun scripts/review-history.ts extract film.json restored.json film.adcut @adcut/composition
```

## Practice and regression

Run `uv run scripts/picture-benchmark.py build PRIVATE_DIR`. Optionally add `--orchard PATH` for the local orchard experiment and `--mod PATH` for the six-second MOD evidence. Keep all client footage private. For training inspect library/index.html, annotated details and clean controls. For a blind evaluation give a fresh reviewer only the blind directory. Save the first pass before revealing the brief. Then use the inspection tool on the same bytes and save assisted observations. Never pass answers.json or the library to the reviewer.

Run `uv run scripts/picture-benchmark.py score PRIVATE_DIR --responses responses.json`. Key responses by opaque case ID with sha256, unaided and assisted arrays of {category,seconds,repair}, approve and costUsd. Use categories attachment, support, shadow, contact, scale, geography, texture, identity, expression, occlusion, style, duplicate, camera, sync, lighting, conflict, missing and wardrobe. Use an empty array for no defects. Use normalized point [x,y] on each finding to evaluate region localization. Have a separate evaluator label repair choices with appropriate true or false. Supply repairSha256 and repairProof {proof,reports} with both independent receipts to count a verified repair. The scorer checks consistency and cannot authenticate pasted reports. Compare like-for-like runs by detection, time localization, false positives on intentional changes, false approvals, repair evidence and cost. Record model and skill version alongside the score.

For orchard regression use score with --orchard-gate on the six-case evaluation folder containing the three original candidates and all three controls. Keep the answer key private. The gate fails on missing expected detections, false approvals, held controls or any assisted control finding. Report extra candidate findings separately.

For the extended orchard regression run `uv run scripts/picture-benchmark.py extend NEW_DIR --original SIX_CASE_DIR` with the immutable original six-case folder. Run score on NEW_DIR with --orchard-gate. Compare original and isolated control groups separately. All four defects must be detected with no false approvals and every control accepted without findings. Do not replace original media, disclose the key or tune the clip labels based on the result.
