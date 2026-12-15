# Seedance 2.5 Prompt Grammar

How a `VideoProjectSpec` maps to a Seedance 2.5 prompt in this repository.

- Model: ByteDance **Seedance 2.5** (`seedance-2.5`)
- Official capability source: <https://seed.bytedance.com/en/seedance2_5> (checked 2026-08-19)
- This grammar is a set of **directives an agent can follow**, not a tutorial.

## 0. Grounding rule

Every directive in this document is grounded in one of two things:

1. **Official capability** — explicitly stated on the official ByteDance Seedance
   2.5 page (source URL above, checked 2026-08-19). These are the facts that
   may appear in prompts, specs and skills as official.
2. **Community practice** — widely used product-surface conventions or
   heuristics that are **not** stated on the official model page. They are
   useful but must always be marked *"community practice, not official"* in
   skills and grammar, and must never be presented as ByteDance guarantees.

The official page (checked 2026-08-19) states these capabilities, which are the
only capabilities this grammar may treat as official:

| Official capability | Implication for prompting |
| --- | --- |
| Audio-video joint generation model | Every prompt must carry audio intent (dialogue / sound design / music). |
| Built for 30-second storytelling; up to 30 s in a single generation | Plan and budget the whole scene within 30 s; write the duration explicitly. |
| Option to extend twice for richer storytelling | > 30 s is achieved by separate extension generations, at most two per video. |
| Motion smoother and more consistent, visuals more realistic | Describe consistent motion and concrete visual detail; avoid contradictory beats. |
| Precise reference control | Use reference images/video to anchor identity, composition and motion; give every reference a single job. |
| Understands reference videos precisely — intention, framing, cinematic language; creative interpretation beyond motion transfer | Reference videos can carry intent, framing and camera language, not just copied motion. |
| Reliable editing across a wider range of audio and visual editing requests | Editing is a first-class mode; audio edits and visual edits can be requested directly. |
| White-model control | Layout and blocking can be directed with neutral white-model/3D-blockout stages. |
| Green-screen editing | Subjects can be keyed out and re-placed in new backgrounds via green-screen workflows. |
| Professional camera movement | Use named, professional camera moves in the prompt. |
| Performance blocking | Characters can be directed with blocking and performance cues. |

Anything else (reference `@`-tag syntax, reference counts, aspect-ratio lists,
first-frame/last-frame mechanics, beat-planning heuristics) is *community
practice, not official* unless the official page later states it.

## 1. How a VideoProjectSpec maps to a Seedance prompt

The repo's canonical input is a `VideoProjectSpec` dict (see
`schema`/`video-project.schema.json`). The compiler
(`src/ai_video_director/compilers/seedance_25.py`) turns it into a single
generation-request prompt. Mapping:

| VideoProjectSpec field | Where it lands in the prompt | Grammar section |
| --- | --- | --- |
| `mode` | Chooses the intro sentence and reference rules | §12 |
| `duration_seconds` | Intro sentence ("A 24-second …") + beat timing | §5 |
| `subject` | Mandatory `Subject:` line | §3 |
| `scene.setting / lighting / mood` | `Scene:` line | §2 |
| `camera.movement / angle / lens` | `Camera:` line | §4, §10 |
| `action` (string or `beats[]`) | `Action:` line | §3, §5 |
| `performance` | `Performance:` line | §11 |
| `audio.dialogue / sound_design / music` | `Audio:` line | §8 |
| `continuity` | `Continuity:` line | §7 |
| `constraints` (array or preserve/modify/forbidden) | `Constraints:` line | §13 |
| `first_frame` / `last_frame` | Becomes a reference image (role: first/last frame) | §6 |
| `references.images/videos/audio` | `Reference roles:` line + `reference_manifest` | §4 |
| `extension.count` | Validated against the official extend-twice limit | §5 |
| `resolution.aspect_ratio / width / height` | Intro sentence aspect + `resolution_hints` | §5 |

Compiled output is a single, well-structured prompt string (English by
default). The compiler validates constraints and raises
`ai_video_director.validators.ValidationError` on violations; the agent should
never hand-roll a prompt that bypasses the compiler.

## 2. Scene description style

**Official grounding:** the page advertises "visuals are more realistic" and
"motion smoother and more consistent". Realistic, consistent output starts with
a concrete, unambiguous scene.

Directives:

- Describe the scene with **concrete visual nouns** (setting, materials, time of
  day, weather, palette). "A rain-soaked concrete alley at 2 a.m., sodium-vapor
  street lamps, steam rising from a vent" beats "a moody alley".
- State **setting, lighting and mood** separately so each can vary in isolation.
- Prefer one dominant spatial idea per scene block. Two settings inside one
  generation increases the chance of incoherence.
- Keep scene vocabulary consistent with the `subject`; never let the setting
  contradict the subject's scale ("a desk lamp the size of a room" is
  incoherent).
- Community practice, not official: keeping the number of distinct scene
  environments low (1–2 per generation) improves consistency. This is a
  heuristic, not a documented guarantee.

## 3. Subject and action clarity

**Official grounding:** the page is built around 30-second storytelling and
precise reference control; a story is only controllable if the prompt says
*what* it is about.

Directives:

- The **subject is mandatory**. It is the answer to "who or what is this video
  about?" — a character, a product, a place, an object. One subject per
  generation.
- Write the subject as a **noun phrase with stable attributes**: "a matte-black
  desk lamp with a warm LED ring", "a grey tabby cat with white paws".
- The **action is what changes**. Break the 30 s into ordered micro-beats
  (`action.beats[]`), each one a single change: "a hand taps the touch
  sensor", "the lamp brightens from 20% to full".
- Use concrete verbs and exact modifiers; avoid vague motion words like "some
  movement" or "interesting transition".
- If the subject must move or be reused, repeat its full noun phrase in the
  continuity line so later beats keep referencing the same object.

## 4. Reference media usage (image / video)

**Official grounding:** "precise reference control"; the model "understands
reference videos more precisely — capturing the intention, framing, and
cinematic language", going "beyond motion transfer into creative
interpretation".

Directives:

- Decide first whether an asset is **editing input** or a **reference**:
  editing modifies the clip itself; a reference informs a new generation.
- Give **every reference exactly one job**: first frame, last frame, subject
  identity, camera grammar, motion template, music rhythm, sound palette. Two
  assets should not both define the same identity or style.
- For reference **videos**, tell the model what to interpret, not just what to
  copy: "reference Video 1 for camera rhythm, but change the subject" makes the
  intent explicit.
- When multiple images show one object, state that they are the same object.
- Community practice, not official: many Seedance product surfaces reference
  uploaded assets inline with markers such as `@Image1`, `@Video1`, `@Audio1`.
  This `@`-tag syntax is a **product-surface convention**, not a documented
  official-page feature; it varies by surface, so confirm the visible workflow
  before pasting a prompt. This repo's compiler emits surface-neutral "Image 1 /
  Video 1 / Audio 1" role statements instead.

## 5. Duration budget

**Official grounding:** "up to 30 seconds in a single generation, with the
option to extend twice" / "supports two video extensions".

Directives:

- `duration_seconds` must be a number in **(0, 30]** — the hard maximum for a
  single generation. The compiler enforces this; no extension flag relaxes it.
- **Write the duration into the prompt** ("A 24-second … video"). Do not leave
  it implicit.
- Plan the 30 s as a complete narrative arc: opening, development, resolution.
  Community practice, not official: a common planning skeleton is hook
  (0–5 s), development (5–16 s), proof/turn (16–25 s), resolution (25–30 s).
  Timing ranges are planning structure, **not** frame-accurate commands.
- For stories longer than 30 s: generate the first 30 s, then create one
  extension generation per additional segment. The official page allows a video
  to be extended **twice**; `extension.count` may be 0–2 and each extension
  generation is still ≤ 30 s. Community practice, not official: review each
  segment before chaining; long chains can drift on face, wardrobe or color.
- Do not write a story that needs > 90 s total in a single spec.

## 6. First and last frame handling

**Official grounding:** the page claims "precise reference control" over
reference images. The first-frame / last-frame workflow itself is documented on
Seedance ecosystem product surfaces, **not** on the official model page — mark
it as community practice / product-surface behavior.

Directives (community practice, not official, until the official page says
otherwise):

- A **first frame** anchors the opening composition and subject appearance. The
  prompt then describes only the transition logic, camera behavior, audio
  intent and what must stay unchanged.
- A **last frame** anchors the ending. When both are supplied, describe a
  *plausible path* between the two states — the generated video moves toward the
  last frame but is not pixel-guaranteed to match it.
- Keep first and last frames close in composition, camera angle, lighting and
  color grade; dramatic differences should be spread over a longer duration.
- Assign the opening and ending jobs to separate frames; do not describe "these
  two are the start and end" without naming which is which.

## 7. Continuity

**Official grounding:** "motion is smoother and more consistent".

Directives:

- Restate the **stable elements** in a `Continuity:` line: subject identity,
  wardrobe/surface details, setting, palette, lighting direction, camera
  height.
- Keep consistent time-of-day, weather and physics across beats; a rain-soaked
  street must stay wet in beat 4.
- Community practice, not official: temporal drift increases with duration; 5–10
  s clips are more consistent than 30 s clips. Use shorter segments or
  references when identity is critical.

## 8. Audio-visual joint generation notes

**Official grounding:** Seedance 2.5 "is a next-generation audio-video joint
generation model"; editing responds to "a wider range of audio and visual
editing requests".

Directives:

- **Always write an `Audio:` line** — dialogue, sound design and music — even
  when the audio is "no dialogue, natural room tone". Audio is generated
  jointly with video; silence it only by saying so.
- Sync audio to action: "the clink of the spoon lands when the bowl is set
  down", "music swells as the camera pushes in".
- Community practice, not official: name the spoken language before the line
  ("Spoken language: Mandarin") and use "no dialogue", "no captions", "no
  background music" as plain negative instructions when needed. Use this only
  for sound/music/captions, which surfaces document reasonably well.

## 9. White-model control

**Official grounding:** the page lists "white-model control" as an advanced
capability for professional production.

Directives:

- Use a **white-model / neutral blockout** to direct spatial layout and
  blocking: positions, proportions, paths and relative scale of subjects and
  props on a neutral stage.
- Describe what the white model controls — arrangement and motion planning —
  and keep the *rendered* surface detail in the scene/performance lines.
- Community practice, not official: the exact way to attach a white-model asset
  (upload as a reference, dedicated input, etc.) is product-surface specific;
  confirm the visible workflow.

## 10. Professional camera movement

**Official grounding:** the page lists "professional camera movement" as an
advanced capability.

Directives:

- Name one dominant camera move per shot: dolly-in, push-in, pull-back, pan,
  tilt, crane-up, tracking shot, aerial fly-over, handheld, locked-off, rack
  focus.
- Pair the move with shot size and angle: "slow dolly-in from medium to
  close-up at eye level".
- Make the move serve the subject and the beat; do not stack unrelated moves in
  one shot ("pan left while craning up while zooming" is a pile-up).
- Community practice, not official: camera terms such as "Dutch angle" or
  "anamorphic feel" are standard production vocabulary but their exact rendering
  is not guaranteed; keep them descriptive.

## 11. Performance direction

**Official grounding:** the page lists "performance blocking" as an advanced
capability.

Directives:

- Direct characters with **blocking**: where they start, which path they take,
  when they stop, who they face.
- Add expression and gesture cues that are small and specific ("she looks at
  the letter, then slowly sets it down") — large gestures are harder to keep
  consistent.
- Community practice, not official: models handle one or two simultaneous
  actions best (a person walking while the camera pans); complex choreography
  is more reliably split into shorter segments.

## 12. Modes

The compiler supports exactly four modes (`MODE_SPECS`):

| Mode | What it is | Required inputs | Official basis |
| --- | --- | --- | --- |
| `text-to-video` | New scene from a written brief | `subject`, `duration_seconds`; no references required | 30 s single generation |
| `image-to-video` | Still(s) anchor appearance/composition, then motion | `subject`, `duration_seconds`, ≥ 1 reference image (incl. first/last frame) | precise reference control |
| `video-extension` | Continues an existing clip | `subject`, `duration_seconds` ≤ 30, ≥ 1 reference video, `extension.count` 0–2 | extend twice, ≤ 30 s per generation |
| `video-edit` | Edits an existing clip (visual or audio) | `subject`, `duration_seconds`, ≥ 1 reference video | reliable editing, wider range of audio/visual edit requests |

## 13. Constraints and honesty rules

- Put negative or fixed requirements in `constraints` — either a flat list of
  hard constraints or a `preserve` / `modify` / `forbidden` block — and join
  them into the prompt's `Constraints:` line ("no text overlays", "no
  captions", "no watermarks").
- Never claim a third-party API feature (native 4K, 72 API routes, relaxed
  moderation, specific pricing, endpoints) as a ByteDance official capability.
- Never copy third-party prompt collections into this repo; examples here are
  original creations.
- Every dynamic claim in skills and grammar carries `source_url` +
  `checked_at: 2026-08-19`; when the official page changes, re-check before
  reusing a fact.
