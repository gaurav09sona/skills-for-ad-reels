# MiniMax H3 Prompting Guide

Applies to: **MiniMax H3** (July 2026), MiniMax's omni-modal video model with native stereo audio.
Hosted on the MiniMax API (`POST /v2/video_generation`, models `MiniMax-H3`, `MiniMax-H3-Highspeed`,
`MiniMax-H3-Lite`, `MiniMax-H3-Max`), the Hailuo AI app, MiniMax Hub, and third-party hosts (fal,
OpenArt, Higgsfield). **Open weights** (`MiniMaxAI/MiniMax-H3`, H3-Base) run locally in ComfyUI
0.30.0+ (templates MiniMax H3 T2V, I2V, R2V) and on SGLang, vLLM-Omni, or diffusers.

Users saying Hailuo 02 or Hailuo 2.3 get H3: those are MiniMax's earlier closed models, and H3 is
the model the MiniMax video API and the Hailuo app now offer.

## Which Prompt Format

The full system is H3-Context-IR (a hosted prompt rewriter) → H3-Base (768p) → H3-Regenerate-2K.
Only H3-Base is open. The format depends on whether Context-IR runs:

| Path | Context-IR | Write |
| ---- | ---------- | ----- |
| MiniMax API, Hailuo app, Hub, hosts | Runs automatically | A **brief** (below) |
| `MiniMax-H3-Max` with `prompt_expansion_mode: disabled` | Off | The **structured** format |
| Local: ComfyUI, SGLang, vLLM-Omni, diffusers | Absent | The **structured** format |

Context-IR is what lifts quality, so local prompts must do its job: long, explicit, in its format.
Its own text-to-video outputs run about 300 words for a 5 s clip; match that density.

## Specs

| Item | Values |
| ---- | ------ |
| Length | 4-15 s, integer (`MiniMax-H3-Max`: 5-15 s). Local: frames at 24 fps on a 17k+5 grid |
| Resolution | `MiniMax-H3`: `768P`, `2K`. Highspeed, Lite, Max: `480P`, `768P`. Local: 768 px short edge |
| Aspect ratio | `21:9`, `16:9`, `4:3`, `1:1`, `3:4`, `9:16`, `adaptive` (API default) |
| Audio | Always on: 32 kHz stereo dialogue, effects, ambience, music |
| Inputs | Keyframes: first frame, last frame, or both. **Or** references: ≤9 images, ≤3 videos and ≤3 audio clips (2-15 s each, 15 s total per type), ≤12 files total |
| Prompt | Required; up to 7000 characters; write it in English |
| Dialogue | Stable in Arabic, Chinese, English, French, German, Italian, Japanese, Korean, Portuguese, Russian, Spanish |
| Negative prompt, seed | **No negative field.** Local runs at cfg 1, so ban lists add the banned thing. State what appears |

- Keyframes and references cannot be mixed in one request.
- API text-to-video needs a concrete ratio; image-to-video always uses `adaptive` (the image sets
  it); reference-to-video takes either, except `MiniMax-H3-Lite`, which needs a concrete ratio.
- Local sizes: both sides multiples of 32, total at most 1344×768: `1344×768` (16:9), `768×1344`
  (9:16), `1024×768` (4:3), `768×1024` (3:4), `768×768` (1:1).
- Local image-to-video: pick the listed size closest to the input image's aspect ratio.
- Local length snaps to 17k+5 frames: 124 (≈5 s, default), 192 (8 s), 243 (≈10 s), 345 (≈14.4 s).
- Local video editing and references use the separate Ref2VA checkpoint (ComfyUI R2V template);
  text and keyframes use FL2VA (T2V and I2V templates).
- Open-weight license: the MiniMax H3 Community License excludes the US, EU, UK, and South Korea
  without a separate license; commercial use of local outputs needs a license sold through Comfy.
  Mention it only when the user asks about local commercial use.

## Hosted: the Brief

Write natural director's prose: style, then the shots in order, with camera, action, dialogue,
and sound. Context-IR expands it, so 60-200 words is enough; fill in what the user cares about
(exact lines, on-screen text, which reference does what). Official briefs:

```minimax-h3
Epic space-opera theatrical teaser: a female captain stands alone before a massive observation window as the
last fleet gathers and jumps away in a blinding flash, the bridge shaking, leaving her behind.
```

```minimax-h3
A 16:9 high-fashion brand campaign. Image 1: mood, setting, film grain. Image 2: character. Image 3: bag.
Image 4: ending logo. Core story: on a desert highway beside a vintage car, the woman takes a black bag from
the trunk, shares a brief quiet moment with the man, then leaves. Tone premium and cool; edit agile and
fashion-forward.
```

- Cite inputs by type and upload order: `Image 1`, `Video 1`, `Audio 1`, each type counted on its
  own. Say what each one controls: character, product, scene, style, motion, camera, voice, logo.
- Relationship sentences work: `Reference the camera movement from Video 1, have the character in
  Image 1 sing, with the vocals matching Audio 1.`, `Voice timbre follows Audio 1.`
- Edit a video by attaching it as a reference video and stating the change: `Edit Video 1: ...;
  keep everything else unchanged.` Continue one with `Continue Video 1 from its final frame: ...`.
- Quote spoken lines and tie them to a visible speaker; quote on-screen text with its placement.
  H3 renders text and brand marks well, so exact short copy is reasonable to ask for.
- The API guide also accepts bracket camera commands after a description (`[pan]`, `[zoom]`,
  `[static]`); write camera moves as sentences instead.

## Local: the Structured Format

### Text, first frame, last frame (FL2VA)

Exactly these parts, in this order:

1. **Alignment line** for keyframe tasks only, then one blank line. Copy it verbatim:
   - First frame: `For the target video, at 0.00 seconds into the target video, <Picture 1> (from
     [Shot 1]) is fully referenced.`
   - First and last: `How the reference pictures align with the target video — Picture 1 (from Shot
     1) aligns with the 0.00-second mark of the target video; Picture 2 (from Shot N) aligns with
     the S.SS-second mark of the target video.`
   - Last frame: `How the reference pictures align with the target video — <Picture 1> (from [Shot
     N]) aligns with the S.SS-second mark of the target video.`
   - `N` is the final shot; `S.SS` is the clip length with two decimals.
2. `integrated_multimodal_description:` the whole timeline: style and opening composition first
   (`[Shot 1] Live-action, cinematic, a medium-wide shot frames...`), then subjects, actions,
   camera, dialogue, and the diegetic sounds tied to each moment.
3. `overall_soundscape:` 1-4 sentences of ambience, action sounds, and non-verbal human sounds
   across the clip. No dialogue or music here. `N/A` only for total silence.
4. `non_diegetic_music:` 1-3 sentences of score only: instruments, tempo, dynamics, no mood words.
   `N/A` for none. Music the characters hear (radio, a band) goes in the description.

Separate the three fields with blank lines. Text-to-video starts directly at field 2.

Keyframe paths: first frame → anchor on the image, then action onset, development, result. First
and last → one shot, the intermediate changes in order, landing on Picture 2 at the end. Last
frame only → a plausible earlier state that converges on Picture 1.

Official text-to-video example:

```minimax-h3
integrated_multimodal_description: [Shot 1] Live-action, cinematic, a medium-wide shot frames a baker opening
the shutters of a small street bakery before sunrise. The camera pushes in with small amplitude at slow speed
as the middle-aged baker with a calm, slightly raspy voice (S1) places a fresh loaf on the wooden counter and
says: <d>[English] First batch of the morning.</d> [Shot 2] At 00:05.000, the camera cuts to a close-up of
steam rising from the sliced bread while the baker's final words carry over from the previous shot.

overall_soundscape: Wooden shutters scrape open over a quiet street as trays clink softly inside the bakery.
The doorbell rings once, followed by light footsteps and the crisp sound of bread being sliced.

non_diegetic_music: A soft acoustic-guitar pattern at a moderate tempo, joined by sparse upright-bass notes and
a gentle fade at the end.
```

### References and video edits (Ref2VA)

Six sections in this order, each label keeping one meaning throughout:

1. `subject_definitions:` one line per tracked item. `<Subject N>` = reusable visible content (a
   person, product, scene, style, motion) and the asset it comes from; `<Picture N>` only when an
   image is a concrete frame or storyboard; `<Video N>` only for a source to edit, continue, or
   take camera, cut, or pacing structure from; `<Audio N>` for audio that is copied or referenced.
2. `summary:` one paragraph that opens with the task types joined by ` + `: `[reference
   generation]`, `[keyframe completion]`, `[video editing]`, `[video continuation]`, `[audio
   reuse]`, `[audio reference]`. Edits continue `The target video is an edited version of <Video 1>.`
3. `retention_analysis:` one line per label, e.g. `<Subject 1> (appears in [Shot 1], [Shot 2]):
   fully_preserved - ...`. Visual markers: `fully_preserved`, `partially_preserved`,
   `attribute_transfer`, `weak_reference`. Audio markers: `fully_copy`, `partially_copy`,
   `reference`, `weak_reference`.
4. `detailed_description:` one or two style sentences, then the shots, 350-500 words for
   generation, with labels at first appearance and wherever they apply (`the shot begins from
   <Picture 1>`, `<Subject 2> (S1) says, <d>[English] ...</d>`).
5. `overall_soundscape:` and 6. `non_diegetic_music:` as above, citing `<Audio N>` where it is
   copied or referenced.

Label numbers follow the ComfyUI connection order (API upload order), counted per type.

## Shared Syntax (structured format)

- **Shots**: `[Shot 1]` has no timestamp. Later shots open with one increasing cut time inside the
  clip: `[Shot 2] At 00:03.500, the camera cuts to...` (or "the shot transitions to"). Never a
  range like `[5s-8s]`. Cut only for a new subject, space, state, viewpoint, or time; a reframe is
  a camera move.
- **Camera**: type + optional amplitude + speed, as a sentence: `The camera pushes in with small
  amplitude at slow speed toward the letter.` Types: zoom in/out, push in/pull out, pan, truck,
  tilt, pedestal, arc shot, tracking shot, static shot, shake slightly/strongly, POV, roll.
- **Speakers**: every voice gets a stable ID `(S1)`, `(S2)`; a duet is `(S1,S2)`. Identity,
  voice traits, and delivery go outside the tag; inside goes only the language tag and the exact
  words: `The quiet young woman (S1) says: <d>[English] I get off at the next station.</d>` End
  each line with `.`, `?`, or `!`; avoid ellipses.
- **Voiceover**: `(S1) says in an off-screen voiceover: <d>[English] ...</d> while his lips remain
  completely closed.`
- **Across a cut**: put `<scenetrans>` at both ends and say the line `continues seamlessly across
  the cut`. Speech cut off by the clip's end gets `<cutoff>`.
- **On-screen text**: in double quotes, verbatim, in its own language: `A red neon sign reading
  "营业中" glows above the doorway.` Spoken words never use quotes.
- **Silence**: no "No music" clauses. Write `non_diegetic_music: N/A`; with unwanted speech, fill
  both sound fields with what should be heard.

## Settings Line

- API: `Settings: 8 s, 16:9, 2K, model: MiniMax-H3`. Image-to-video: `ratio: adaptive`. For a
  2K result from a 768P draft, the regeneration endpoint re-runs the same content.
- Local: `Settings: ComfyUI MiniMax H3 T2V, 1344×768, 192 frames (8 s) at 24 fps`. Name the I2V or
  R2V template for keyframes or references.
