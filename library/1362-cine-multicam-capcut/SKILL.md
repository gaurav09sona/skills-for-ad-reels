---
name: cine-multicam-capcut
description: 'Use when the user drops or points at a local talking-head or performance video and wants a cinematic multi-camera edit generated from it — one real take re-filmed by several virtual MOVING cameras (slow dolly in, lateral travelling, handheld close-up, detail insert, one fast precision arc, long-lens observational, crane reveal) with clean hard cuts between them, no on-screen text, the whole take carried as ONE prompt for Seedance 2.5. Built for a host agent that uploads the video and calls the model on the user''s behalf: the exact video duration is declared inside the prompt, and the validated prompt travels verbatim — never condensed, paraphrased or reassembled before generation. Triggers on /cine-multicam-capcut, "cinematic multicam", "moving cameras on this take", "re-film this take from several angles", or a dropped .mp4 plus a request for cinematic camera movement. NOT for edits that need on-screen text, captions or kinetic supers; NOT for cutting between static locked-off angles.'
---

# /cine-multicam-capcut: One Take → Cinematic Moving Multi-Camera

## Overview

Turns ONE real take into a Seedance 2.5 prompt that re-films it from several virtual cameras that PHYSICALLY MOVE, with clean hard cuts between shots (the moves are catalogued in Movement presets below). The prompt **preserves the uploaded source video**: performance, dialogue, timing, lip sync and original audio all frozen; only the cinematography changes. It does NOT describe or regenerate the scene.

The camera moves WITHIN shots and the edit cuts hard BETWEEN them, following a dramaturgical arc, with per-rig physical imperfections and no text layer. Sweet spot: takes of ~15–30s.

**The video travels WHOLE — one prompt for the full take.** No segmentation into parts, no per-generation length cap, no stitching. The verifier rejects segmentation.

**TEMPLATE STATUS: EXPERIMENTAL v0.** The camera grammar comes from one live generation; the transport contract was hardened by real host incidents (see the countermeasure table). This exact combination — the whole-take cine grammar carried through a host agent — is not yet production-validated. Shot design varies per video, so verification is structural, not byte-frozen. When a generation misbehaves, record the user's defect report verbatim: those reports become the v2 countermeasure table.

Core principle: **the skeleton's load-bearing sentences are fixed; the shot list is designed per video from what actually happens in it** — eyes (frames) + ears (word timestamps) together, never audio alone.

**Plug and play: the video is the only input.** The prompt must run on a bare upload. Never require the user to produce, crop or attach face references or any other asset; the base video already carries the identity, and the prompt says so explicitly.

## PROMPT IMMUTABILITY — read this before anything else

**The validated prompt is a payload, not a draft.** Everything after validation is transport, not authorship.

- Send it to Seedance 2.5 **exactly as validated**: no summary, paraphrase, translation, reordering, condensing, reformatting, merging or reconstruction. Section headers, fixed sentences, timecodes, punctuation, capitalisation and block order all travel unchanged.
- Never build "a shorter version for the model". The text shown to the user, the text in the saved `.txt` and the text sent to the generator are ONE text.
- Where the generation tool accepts a file path, pass the saved `.txt` path instead of pasting content. A path cannot be paraphrased.
- If the tool refuses the full prompt (length cap, format restriction, field limit), **STOP and tell the user.** Never silently shorten it to make the call succeed.
- If anything must change after validation, re-run the verifier and ask for approval again. Never edit silently.

**Full fidelity starts at the FIRST draft, not at validation.** The prompt is authored directly into the saved `.txt`, and every time it appears in the conversation — draft, checkpoint, validation, delivery — what is shown is the file's verbatim content, in full. A "short version", "preview version" or "summary version" must never exist at ANY stage. At the checkpoint the skeleton is shown IN FULL, every fixed sentence reproduced verbatim, with only genuinely unfilled zones as `[...]` tokens — never a placeholder like "[Fixed continuity language remains unchanged]". If message limits cannot fit the full prompt, split it across consecutive messages; never condense it to fit. Summaries are welcome AROUND the prompt (shot tables, explanations, checklists) but never OF it: prose may describe it, only the file may represent it.

Why this is a whole section rather than a footnote: **the structure IS the mechanism.** A timecoded, sectioned prompt is read as a technical script and obeyed; a paragraph is read as mood and improvised over. Both failures behind this rule — the condensed payload and the elided checkpoint preview — are in the countermeasure table.

## Input

Local video file only (the user's own footage) — and nothing else. **The base video is the only asset the user ever provides**: facial identity is taken from the footage itself, never from attached reference images. If the user only has a URL, ask them to save it locally first. If more than one video could be "the video", ask — never guess via `ls -t`.

## Step 0 — Preflight (first run, or on any missing-tool error)

```bash
python "<this skill's base directory>/scripts/check_env.py"
```

Relay anything missing with its install command; never install without permission. If it passed recently in this session, skip to Step 1.

**Whisper is the transcription source, and installing it is worth insisting on.** Word-level timestamps are what let cuts land on real phrase boundaries instead of guesses. If `openai-whisper` is missing, ask permission once, then work down this ladder and stop at the first that succeeds:

```bash
pip install -r "<this skill's base directory>/requirements.txt"
pip install -U openai-whisper
python -m pip install -U openai-whisper
pip install --user -U openai-whisper
```

**Last resort only — the host's own transcription.** If every install fails in this environment, fall back to the transcription the host agent provides, and say so plainly to the user: its timings are coarser than Whisper's word-level output, so cuts land less precisely on phrase boundaries. Then apply the Step 2 sanity check with double care — a host transcript is exactly the kind that arrives with silent holes.

**This order is deliberate and must not be inverted.** Host-first transcription was tried as the default and deliberately reverted. It is the fallback, never the starting point — do not "simplify" the ladder away.

## Step 1 — Ingest

```bash
python "<this skill's base directory>/scripts/beats.py" "<video path>"
```

Report `LANGUAGE` and `DURATION` to the user — `DURATION` rounded to one decimal becomes the `[DURATION]` value in the prompt's first CRITICAL line, so the generator receives the exact target length up front. Flags: `--cuts N` (shots − 1), `--language <code>`, `--force`, `--model medium`. Only ever transcribe through `beats.py`: it caches Whisper's JSON as `<video stem>.json` (model `small`), and ad-hoc whisper runs with other models or formats fork that cache and litter the video's folder.

Then extract frames at 1 fps into a namespaced directory. The prefix keeps this skill's 1 fps frames separate from other tools that sample the same video at different rates — mixing frame sets blends incompatible timelines, while a second run of this skill on the same video costs nothing:

```bash
mkdir -p "<video dir>/frames_cine_<video-slug>" && ffmpeg -y -loglevel error -i "<video>" -vf fps=1 "<video dir>/frames_cine_<video-slug>/frame_%04d.jpg"
```

## Step 2 — Breakdown (eyes + ears together)

**Transcription sanity check first.** On a talking-head take, if `WORDS` covers well under the video's span, or shows multi-second silent holes in the middle of visible speech, treat the transcription as SUSPECT — the audio may have arrived degraded through the host. (Observed: a host agent received ~40% of the speech, reported whole sentences as "silence", and built the design on a fantasy timeline.) Show the user the gaps and get confirmation before designing; never design "silence" shots around audio you cannot verify.

Read ALL the 1 fps frames alongside `WORDS` — frame `k` covers second `k−1`. Never analyze audio alone: it cannot see gestures, objects or wardrobe. Open the breakdown with an honesty header: `Frames analyzed: N of M`.

Produce the breakdown table: time range → spoken phrase → visual event (gesture, gaze shift, object interaction, posture change, framing change).

**Base-video fitness triage** (the method assumes one clean take; check reality):
- Built-in cuts, wardrobe/background/lighting swaps? → list them frame-accurately; they become a `BASE VIDEO STRUCTURE` section and cut-point candidates. Warn the user this is advanced use — the method's home turf is a single continuous take.
- Burned-in captions, REC overlays, watermarks? → `BURNED-IN GRAPHICS` section: locked in screen space, unchanged by new angles. Warn: burned-in text is the top drift risk on new viewpoints.
- Ending loops into the opening? → the closing shot should resolve toward the opening framing instead of the default crane-out.

**Zoom pass**: for each candidate cut point (`NAIVE_CUTS` + visual events), pin the exact action moment with 2–3 extra frames:

```bash
ffmpeg -y -ss <T> -i "<video>" -frames:v 1 -q:v 2 "<video dir>/frames_cine_<video-slug>/zoom_<T>s.jpg"
```

## Step 3 — Shot design (judgment; the scripts only report facts)

`NAIVE_CUTS` is a deterministic first guess — **never deliver it unrefined.** Design the shot list:

- Shot count by duration: ≤12s → 4–5; 12–20s → 5–6; 20–30s → 6–8; >30s → warn (the technique shines on 15–30s) and design for the strongest window or expect truncation.
- Cuts land on phrase starts or at the START of a silence (round the previous word's end up to one decimal: word ends 3.98 → cut at 4.0), never mid-word; Whisper's hyphen-split words count as ONE word. A frame-verified visual event (gesture start, object pickup, built-in swap) may override the naive window — motivated beats mechanical.
- **Semantic cuts**: when the speech names something visible ("this camera", "these cards"), the insert or reframe lands on those words.
- Arc: default CALM → CURIOUS → INTIMATE → DETAIL → ONE DYNAMIC SURPRISE → OBSERVATIONAL → EXPANSIVE — adapt it to the video (loop-ending videos resolve to the opening framing; a video's own escalation can invert the arc). Every shot gets a FUNCTION (intimacy / reveal / detail / energy / observation / calm), not just a look.
- **Contrast rule: at most ONE dynamic-surprise move** (the fast precision arc or equivalent). If everything is spectacular, nothing is.
- Durations uneven, each shot ≥ ~2s, timecodes chained to one decimal, first at 00:00.0, last ending exactly at `DURATION` rounded to one decimal.
- **Double anchor**: every shot body ties its timecode to an action or spoken moment ("as he lifts the card", "while she turns to the window").
- Screen direction: keep the subject's eyeline consistent; when crossing to the opposite side, say so deliberately — never flip orientation in a disorienting way.

## Step 4 — Present, then MANDATORY checkpoint

Show the user, in this order:
1. Two lines on how it works: the prompt freezes the performance and audio; several virtual moving cameras re-film the same moment, and the edit hard-cuts between them — that's why it looks like a real multi-cam shoot.
2. The breakdown table + any triage findings (built-in swaps, burned-in graphics, loop ending).
3. The proposed shot list, each shot justified (which phrase or gesture motivates the cut, its function in the arc, which one is the dynamic surprise).
4. The skeleton below IN FULL (see PROMPT IMMUTABILITY).

Then ask the user directly — a structured question control if the host offers one, plain chat otherwise — **before filling anything**:
- Accept the shot list and timestamps, or adjust?
- Accept the arc/energy? Which shot is the dynamic surprise — or none?

Never skip this checkpoint or deliver before it is answered — even if the user seems in a hurry, or away. The observed baseline failure is shipping a finished prompt unchecked; present and wait.

## Step 5 — Fill the skeleton

Mutate ONLY: `[DURATION]` (the real video duration from `beats.py`, one decimal — it appears TWICE in CRITICAL's opening line and both must carry the same number, which must also equal the sum of the shot timecodes; the verifier cross-checks all of them); the shot headers + bodies (designed in Step 3); `[N]` and the arc line in CAMERA RHYTHM; the IMPERFECTIONS lines (keep only the rigs actually used); the tone sentence in FINAL FEEL; subject words ("The man"/"his" → whoever is on screen); the CRITICAL variant; the optional sections. Everything else is load-bearing — reproduce it exactly, including the negatives list.

CRITICAL variants (pick by what the video actually contains):
- **With dialogue** — as in the skeleton below.
- **Person, no dialogue** — replace the performance line (the one beginning "The man must CONTINUE SPEAKING") with: `Preserve the exact original performance, timing, gestures, actions, body movement, object interactions and original audio. Do not introduce dialogue or artificial speech. The ORIGINAL AUDIO must continue seamlessly across every cut.` In CONTINUITY, replace the mouth/voice sentences with `The original audio never restarts.`
- **No people** — replace it with: `Preserve the exact original movement, object positions, environmental behavior, timing and chronological sequence. The ORIGINAL AUDIO must continue seamlessly across every cut.` and adjust CONTINUITY the same way.

Optional sections (from triage; placed between CRITICAL and CAMERA SEQUENCE, in this order):
- `BASE VIDEO STRUCTURE` — frame-accurate list of the base video's own cuts/swaps, ordered preserved: `Preserve every built-in cut and swap exactly as content; never smooth, fix or beautify them.`
- `BURNED-IN GRAPHICS` — `Keep all burned-in captions and graphics locked in screen space, unchanged by the new camera angles.`

## Step 6 — Verify, save, deliver

Save as `<video basename>_cine_multicam_prompt.txt` next to the video, then:

```bash
python "<this skill's base directory>/scripts/verify_prompt.py" "<saved .txt>" --duration <DURATION>
```

It must print `PASS` (structure, the duration declared twice and matching the real one, chained timecodes summing to the duration, declared shot counts matching the blocks, one dynamic max, no foreign-format tokens, negatives intact) — and it prints the payload fingerprint (`payload: <N> characters, sha256:<hash>`): record both numbers, they are the transport check. Fix and re-run on `FAIL`; take its `WARNING`s back to the user if they touch anything they chose. Show the prompt in a fenced code block — the file's verbatim content, in full (split across messages if limits force it; never condense).

### Generation gate — two steps, never one

**Step A — build and validate.** Produce the prompt, save it, run the verifier to `PASS`. Do NOT generate anything yet. Hand the prompt to the user and wait.

**Step B — generate.** Only after the user approves, send the saved prompt **exactly as validated** — prefer passing the `.txt` file path where the tool accepts one (a path cannot be paraphrased). Immediately before calling the generator, state these four facts out loud, read from the saved file:

1. shot count, and that it matches the number declared in CAMERA RHYTHM and CONTINUITY;
2. the chained timecodes and the total against the real video duration;
3. the number of dynamic moves (at most one; zero only if the user chose none at the checkpoint);
4. **the character count and `sha256` fingerprint of the payload you are about to send, and that both equal what the verifier printed.**

Fact 4 is the one that cannot be faked by intent. If the payload you are about to send does not have the same length and fingerprint the verifier reported, it is not the validated prompt — stop and say so.

**You perform the generation.** Upload the source video yourself and send the validated prompt to Seedance 2.5 — nothing else is attached: no reference images, no extra assets. The user is not asked to paste anything anywhere. Before uploading, make the base video upload-safe with a lossless remux (a real host upload failed with "moov atom not found" when the mp4's index sat at the end of the file; the remux takes seconds and re-encodes nothing):

```bash
ffmpeg -y -i "<video>.mp4" -c copy -movflags +faststart "<video>_upload.mp4"
```

One honest caveat to pass on when identity fidelity matters most: sending the validated prompt and video directly through the model's own interface remains the most reliably identity-stable path. Then the experimental notice: *this template is v0; if the generation drifts identity, morphs a cut, resets a gesture, restarts audio, or truncates/pads the duration, report exactly what broke — each report hardens the next version.* The prompt body is ALWAYS in English, whatever language the conversation or video is in.

## The canonical skeleton (EXPERIMENTAL v0 — load-bearing lines are fixed)

```
Edit the attached BASE VIDEO.

CRITICAL
The BASE VIDEO is exactly [DURATION] seconds long. The generated video must have this exact same duration of [DURATION] seconds — never shorter, never longer.
The man must CONTINUE SPEAKING throughout the entire video exactly as in the original base video. Preserve his exact dialogue, voice, timing, lip sync, expressions, gestures and body movement. The ORIGINAL AUDIO must continue seamlessly across every cut.
Think of this as ONE uninterrupted speaking performance filmed simultaneously by several different cameras.
THE PERFORMANCE NEVER CHANGES. ONLY THE CAMERA AND EDITING CHANGE.
Preserve the same man, clothing, [room, furniture, background], lighting and color.
His facial identity must be taken entirely from the BASE VIDEO itself and stay identical from every new viewpoint.

CAMERA SEQUENCE

[MM:SS.d]–[MM:SS.d] — [SHOT NAME]
[Shot body: start position → movement → speed → trajectory → end position. Double anchor ("as he ..."). What continues from the original performance. One imperfection detail. 2–4 sentences.]

[... 4–8 shot blocks, chained, uneven durations, summing to the exact video duration ...]

CAMERA RHYTHM
Controlled, cinematic, easy to read. No constant cuts. Use [N] distinct shots of uneven durations. Progression: [ARC]. Clean hard cuts only — no transitions, no morphs, no artificial effects.

REAL CAMERA IMPERFECTIONS (occasional, almost subconscious — never constant, never exaggerated)
Handheld: subtle irregular micro-movement, tiny framing corrections, occasional momentary soft focus.
Dolly/travelling: slight physical vibration, natural acceleration and deceleration.
Long lens: subtle telephoto vibration, minor focus breathing, slightly late reframing.
Fast precision moves: precise trajectory, real acceleration, natural motion blur, tiny settling movement when stopping.
Crane: smooth physical inertia, subtle vibration during movement.

CONTINUITY — ABSOLUTELY CRITICAL
Every shot represents the exact chronological moment occurring in the BASE VIDEO. Nothing resets because of a camera cut. Actions and gestures never repeat. Object interactions never restart. Dialogue and audio never restart. When his face is visible, his mouth matches the exact words at that timestamp. When his face is out of frame, his original voice continues normally. All shots respect the original screen direction: his eyeline stays consistent, and camera positions never flip him to the opposite side of the frame in a disorienting way. Imagine [N] real cameras filming the SAME performance simultaneously and the editor simply switching between them.

FINAL FEEL
[One or two tone sentences matched to the video's world.] The camera should enhance the performance, never compete with it.
Same scene. Same person. Same performance. Same dialogue. Same voice. Same timing. ONLY THE CINEMATOGRAPHY CHANGES.
No new dialogue. No replacement voice. No silent montage. No new actions, characters or objects. No camera equipment, rigs or crew visible in frame. No music. No subtitles. No identity drift. No slow motion. No speed ramps. No time remapping.
```

## Movement presets (offered at the checkpoint)

| Preset | Feeling | Body wording seed |
|---|---|---|
| Slow dolly in | intimacy, attention | `Perform a very slow, elegant physical dolly in, starting at [distance] and ending [closer], keeping [subject] near the center of frame` |
| Lateral travelling | energy, parallax | `Smooth lateral travelling [left/right] around [subject]; foreground elements create natural parallax` |
| Handheld close-up | intimacy, realism | `Close-up, slightly off-axis. Subtle irregular handheld movement, tiny operator breathing, small framing corrections` |
| Detail insert | emphasize an action | `Close detail of [hands/object]. Very short, slow travelling move. Shallow depth of field. [Subject]'s voice continues while the face is out of frame` |
| Precision arc (THE dynamic one) | precision, surprise | `The one noticeably dynamic move. A precision camera move pulls [backwards / upward / around] [subject], curving along a single arc, fast but elegant, accelerating then decelerating naturally, with realistic motion blur at the fastest point, and a tiny settling movement when it stops` |
| Long-lens observational | candid, documentary | `Viewpoint from farther away, longer lens, filmed partially through foreground elements; subtle telephoto vibration, tiny late reframing` |
| Crane up + pull back | reveal, scale, ending | `Smooth crane up combined with a gradual dolly back, slowly revealing [environment]; finish on a slightly asymmetrical wide composition` |
| Static wide | calm, contrast | `Locked-off wide shot; [subject] centered, still performing; the frame simply observes` |
| Rack focus | redirect attention | `Focus shifts deliberately from [A] to [B] and settles` |

**Standard cinematography vocabulary is fine** — dolly, travelling, crane, jib and long lens all generate correctly, and so do angle names like a high or low angle. The ONE exception is a robotic arm: naming it renders it as a physical prop in the scene. Write `a precision camera move` instead and describe the trajectory.

## Do NOT (observed failure modes this skill exists to prevent)

Rules whose full story lives in the countermeasure table are marked →; the table carries the defect and the date.

- Do NOT write a generative scene-description prompt — character sheets, setting paragraphs, "CAM A/B/C" lists. That recreates the scene from text and guarantees identity drift. The template preserves the uploaded take.
- Do NOT paste the dialogue or any transcript into the prompt (no `DIALOGUE MAP`, no quoted lines): it invites the model to REGENERATE the speech instead of preserving the source audio. The verifier rejects unknown sections for exactly this reason.
- Do NOT condense, paraphrase, summarise, translate or reassemble the validated prompt before generation, and do NOT quietly shorten it because the tool rejected it — stop and report the rejection. →
- Do NOT generate in the same turn you validate. Validate, hand the prompt over, wait for approval, then generate.
- Do NOT let the shot count declared in CAMERA RHYTHM and CONTINUITY drift from the number of shot blocks actually written. →
- Do NOT trim, split or segment the base video into parts, and do NOT impose a per-generation length cap — the whole take travels as ONE prompt, by design.
- Do NOT write "robot arm" or "robotic arm" anywhere in the prompt; write `a precision camera move` and describe the trajectory. →
- Do NOT ask the user for face reference images, or tell them to crop or attach any asset. Base video in, edit out — the skeleton's identity line says so explicitly.
- Do NOT skip the checkpoint or deliver before it is answered. "The user is in a hurry / away" does not waive it; present and wait.
- Do NOT transcribe outside `beats.py` (no ad-hoc whisper models, formats or output dirs — the observed baseline forked the cache with `large-v3-turbo --output_format all`). One cache: `<video stem>.json`, model `small`. And do NOT reach for the host's transcription before exhausting the install ladder in Step 0.
- Do NOT borrow grammar from other multi-camera formats. `* At [Xs]:`, `From [Xs] to [Xs]`, `Hard cut to a`, "kinetic super", "Whip the camera", "Instantly snap", and any `SUPER:` line or KINETIC SUPERS section belong to static-angle, camera-whip or on-screen-supers templates and have no place here; the verifier fails on all of them.
- Do NOT hand over `NAIVE_CUTS` unrefined, cut mid-word, or split mechanically into equal blocks — durations must be uneven and cuts motivated (phrase, gesture, or built-in swap).
- Do NOT write more than one dynamic-surprise shot, and do NOT go under ~2s per shot without the user choosing it at the checkpoint (the observed baseline shipped a 1.4s shot unasked; the verifier warns).
- Do NOT "fix" the base video: its built-in jump cuts, ugly segments and burned-in captions are content to preserve, not defects (triage, Step 2).
- Do NOT invent Seedance 2.5 specs (generation-length cap, resolution limits are unverified). If a generation truncates or refuses, record the facts for v2 instead of guessing workarounds into the prompt.
- Do NOT deliver without a `PASS` from `scripts/verify_prompt.py` on the saved file, and do NOT save under any name but `<video basename>_cine_multicam_prompt.txt`.

## Countermeasure table (defects reported from live generations)

Each row is a real defect a user reported after generating, plus the fix now baked into the skill. This is how the EXPERIMENTAL template hardens — never delete a row, and add one every time a generation misbehaves.

| Reported defect | Date | Countermeasure |
|---|---|---|
| Naming the rig ("a precision cinema **robot arm** pulls backwards…") made the model render an actual robotic arm into the scene as a physical prop. | 2026-08-18 | Swap the machine for the move, keeping the sentence intact: **`a precision camera move pulls backwards, rises slightly and curves around him`** — user-validated, generated correctly. The verifier fails on "robot arm" and "robotic arm"; the negatives list carries `No camera equipment, rigs or crew visible in frame.` |
| *(scope note, not a defect)* The first fix banned the whole equipment family — crane, dolly, jib, steadicam, gimbal, tripod, drone, slider — on the theory that any rig noun could render as a prop. **None of them ever failed**, and replacing them with periphrasis made the prompt vaguer. Reverted. | 2026-08-18 | Ban only what a real generation broke on. If `crane` or `dolly` ever renders as a prop, add a row then. The same principle later removed "extreme high angle" from the foreign-token list: it is standard vocabulary, and a legitimate high-angle shot was failing on it. |
| A host agent validated the prompt, then rewrote it into one condensed paragraph before calling the video model — losing every section header, the camera-imperfections block and the fixed continuity sentences — and reported the result as "verified". | 2026-08-18 | PROMPT IMMUTABILITY at the top of this skill, plus the two-step generation gate. The verifier prints the payload's character count and sha256 fingerprint, so "I sent the validated prompt" becomes a checkable claim instead of an intention. |
| The same condensed prompt declared "7 distinct shots" while carrying 8, leaving the model with two contradictory instructions. | 2026-08-18 | The verifier fails when the count declared in CAMERA RHYTHM or CONTINUITY does not match the number of shot blocks written. |
| The summarizing habit started at the CHECKPOINT, not at generation: the skeleton preview replaced fixed sections with placeholders ("[Fixed continuity language remains unchanged]"), and the final payload was later condensed the same way. | 2026-08-21 | Full fidelity from the first draft: the prompt is authored into the file and every display is the file's verbatim content; fixed sections are never elided at any stage; message limits mean splitting, never condensing. CRITICAL also opens by declaring the video's exact duration, which the verifier cross-checks against the real duration and the timecode sum. |
| Host-side ingestion delivered only ~40% of the speech: whole sentences reported as silence and the breakdown built on a fantasy timeline. The agent's process discipline held — its senses failed. | 2026-08-25 | Transcription sanity check in Step 2: a talking-head whose WORDS shows mid-speech holes is treated as suspect ingestion and surfaced to the user before any design. Never design around unverifiable silence. |
| Host-first transcription was made the default to avoid installing Whisper, and cut precision dropped: without word-level timestamps the cuts stopped landing on phrase boundaries. | 2026-08-26 | Reverted, and the order written down explicitly in Step 0: exhaust the install ladder first, and only then fall back to the host's transcription — with the user told the timings are coarser. The fallback must never be promoted back to the default. |
