# Semantic Scene Mapping

Use this workflow to turn a voiceover into an evidence-backed visual edit. The voiceover is the semantic and timing ground truth. Do not rewrite, shorten, reorder, or invent spoken meaning unless the user explicitly requests a script change.

## Required outputs

Create these project-local artifacts:

- `work/transcript.raw.json`: untouched ASR output with word timings and confidence.
- `work/transcript.corrected.json`: verified words with the original audio timing preserved.
- `work/copy_beats.json`: narrative/header/tag beats only; it must not choose footage or control visual cuts.
- `work/semantic_visual_map.json`: every footage cut, source interval, crop, evidence frame, and semantic confidence.
- `work/source_index/targeted_frames/`: stills named for each beat that prove each match.
- `work/semantic_qc.json`: gate results and unresolved items.

Never reuse timestamps, scene maps, clips, code, or rendered frames made by Claude, Fable, another agent, or a competing edit. Keep this run in its own project directory and derive every decision from the supplied voiceover and independently inspected sources. Only depart from this isolation rule when the user explicitly asks for comparison in the current request.

## 1. Transcribe and align Hinglish accurately

1. Probe the audio and record exact duration, sample rate, channels, and SHA-256.
2. Transcribe with word-level timestamps and language detection. Hinglish may switch between Hindi and English within one sentence; do not force one language over the other.
3. Listen to every low-confidence token and every proper noun at normal speed, then at a slower speed if needed. Correct game, character, location, weapon, form, and ability spellings using canonical references.
4. Correct text without moving a word outside its audible span. If an ASR word is split or merged, redistribute its existing time range; do not manufacture timing from reading speed.
5. Mark unresolved audio as `uncertain: true` with candidate spellings. Do not silently guess.
6. Verify that words are monotonic, non-overlapping, within audio duration, and that captions contain no words absent from the voiceover.

Example corrected word:

```json
{
  "text": "Rock Solid",
  "startMs": 12340,
  "endMs": 13010,
  "asrText": "rock solit",
  "confidence": 0.97,
  "correctionEvidence": "Audible phrase plus canonical in-game ability name"
}
```

Timestamps above are illustrative only. Always derive timings from the current voiceover.

## 2. Extract atomic spoken beats

Split the corrected transcript whenever the subject, claim, action, object, form, location, or consequence changes. A beat must be small enough that one precise visual requirement can prove it.

For each beat record:

- `id`, `fromMs`, `toMs`, and verbatim `spokenText`.
- `entities`: exact named characters, bosses, factions, or locations.
- `action`: the visible verb or state change.
- `objects`: exact weapon, item, form, spell, or environmental element.
- `claim`: what the sentence asserts.
- `visualRequirement`: a falsifiable description of what must be visible.
- `forbiddenSubstitutes`: similar-looking characters, weapons, phases, or generic combat that would make the claim false.
- `matchMoments`: important spoken word spans that must overlap their on-screen proof.
- `priority`: `critical`, `supporting`, or `bridge`.
- `researchQueries`: canonical names and likely encounter/chapter terms.

Do not let `copy_beats.json` control cuts. It exists for headings, context tags, caption grouping, and narrative structure. One copy beat may contain several visual cuts, and one continuous visual may span several copy beats when it remains semantically exact.

## 2b. Build the no-show window for every named subject

For each character, weapon or form the script names, record the millisecond of
its **first mention**. Everything before that is a no-show window for that
subject: it must not appear on screen, however good the shot is.

Write it into the beat ledger as a field, not as a note you intend to remember,
and verify it with an evidence sheet built from only the pre-reveal cuts, several
frames per cut, rendered through the delivered crop. Nothing else catches it -
a spoiled reveal passes every technical gate.

Then land the reveal on the caption page that carries the name, and put that name
on a page of its own so it reads as a beat rather than as part of a sentence.

## 2c. Match the subject's state, not only their identity

An identity check asks "is this the right character?". That is half the job. Also
ask "is this the right *version* of them for this sentence?"

A boss shown wounded and disarmed under his opponent's weapon is unmistakably the
right character - and completely wrong underneath narration arguing he was
untouchable. The frame contradicts the claim while passing every identity gate.

So record, per beat, the state the line requires: dominant, cornered, calm,
enraged, defeated, unaware. Then check each cut against it. Aftermath footage is
the usual trap, because it is where the cleanest close-ups of a character live.

## 3. Find the exact canonical scene

Research independently. Confirm identity and encounter context before selecting footage.

1. Resolve every proper noun to its canonical spelling and game/version.
2. Locate the exact encounter, cutscene, phase, attack, transformation, weapon, or reaction described by the beat.
3. Use textual sources only to locate or verify a scene; the final match must be proven by inspected video frames.
4. Prefer footage where the required entity and action are unambiguous, centered, and readable in a vertical crop.
5. Register the source in the rights manifest before deriving clips. See `source-rights-and-research.md`.

Do not accept “same game,” “same boss arena,” or “similar weapon” as a semantic match. When the voiceover names a character, weapon, form, or physical action, that exact element must be on screen during the corresponding words.

## 4. Inspect sources with hierarchical contact sheets

Never scrub a long video randomly or trust a title/thumbnail.

1. **Coarse pass:** probe the file, then sample roughly 24–40 evenly spaced frames across its full duration. Label every tile with source time.
2. **Regional pass:** around each plausible region, sample every 2–5 seconds to identify the correct sequence and phase.
3. **Fine pass:** around each candidate action, sample every 250–500 ms and inspect full-resolution frames.
4. **Motion preview:** render a short low-resolution preview around the proposed in/out points. A still can misidentify the subject or action.
5. Save the strongest proof stills in `work/evidence/` and reference them from the visual map.

Repeat the hierarchy when a candidate fails. Contact-sheet sampling intervals are search aids, not final cut boundaries.

## 5. Build the visual map

Each item represents one visual cut. Use source-relative milliseconds and explicit evidence.

```json
{
  "id": "beat-slug-cut-01",
  "spokenBeatId": "beat-slug",
  "fromMs": 12000,
  "toMs": 15100,
  "spokenBeat": "verified words covered by this cut",
  "visualRequirement": "Exact named character visibly performs the stated action with the stated weapon",
  "entities": ["Canonical character name"],
  "action": "Canonical action or state",
  "objects": ["Canonical weapon or form"],
  "sourceId": "source-001",
  "sourceStartMs": 482000,
  "sourceEndMs": 485100,
  "focusX": 50,
  "focusY": 46,
  "zoom": 1.08,
  "cropReason": "Keep actor and weapon legible in the locked vertical screen",
  "matchMoments": [
    {"word": "weapon-name", "fromMs": 13200, "toMs": 13650, "proofVisible": true}
  ],
  "evidenceFrames": ["work/source_index/targeted_frames/beat-slug_source-001_483200.jpg"],
  "semanticConfidence": 0.96,
  "reviewNotes": "Identity, phase, action, and object verified in motion"
}
```

The numbers are schema examples, never reusable timing. Enforce:

- Timeline intervals are ordered, inside voiceover duration, and have no accidental gaps or overlaps.
- Source intervals exist and are long enough for the timeline interval after any speed change.
- Every item resolves to a registered `sourceId` and at least one inspected evidence frame.
- Crop and zoom keep the required actor/action/object visible throughout, not only in the evidence still.
- A new cut may occur inside a spoken beat when needed to show a newly named entity or action.

## 6. Semantic QC gates

Run a second pass after editing, preferably in reverse beat order so narrative familiarity does not hide mismatches.

- **Identity:** every named entity is the correct canonical entity and phase.
- **Action/state:** the exact stated action, transformation, reaction, or condition is visibly occurring.
- **Object:** the stated weapon/item/form is visible; a different object is a hard failure.
- **Word overlap:** critical proof appears by the matching spoken phrase and remains readable long enough to register. Target no more than about 150 ms perceived offset; use frame inspection when uncertain.
- **Continuity:** no cut contradicts the narration before or after it.
- **Vertical legibility:** required proof survives the final crop at phone size.
- **Evidence:** each critical beat has a full-resolution still plus motion verification.
- **Confidence:** critical beats require `semanticConfidence >= 0.90`; all other asserted beats require `>= 0.80`. Confidence is not a substitute for evidence.

Write each result to `work/semantic_qc.json`. Do not mark the video deliverable while any asserted beat fails.

## Failure rules

- If a transcript word remains uncertain, keep listening and verify canonical terms; never build a scene around a guess.
- If footage shows the wrong character, weapon, phase, form, or action, reject it even when it looks dramatic.
- If exact footage cannot be found, continue research with new canonical queries and source candidates. Do not fill the gap with a similar-looking substitute.
- A neutral establishing shot is allowed only for a non-assertive bridge and only when it does not imply false proof.
- If the exact scene exists but no authorized usable source is available, stop before final delivery and report the specific rights blocker.
- If meaning can only be fixed by changing the voiceover, request explicit user approval; do not silently edit the narration.
- Never inherit confidence from filenames, descriptions, thumbnails, prior edits, or another model's map. Confidence comes from direct frame and motion inspection.
