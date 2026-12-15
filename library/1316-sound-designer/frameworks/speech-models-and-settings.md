# Speech models and settings

Verified: 2026-12-07

Read when choosing the ElevenLabs model and settings for a spoken line.
Use it to write the `voice` rows of the `sound-pass` and the sound brief
the generation specialist turns into `promptData` and `settings`. Not for
casting (see the cast-a-brand-voice playbook). The adapter in
`packages/media-gen` names the models it offers; where it and this file
differ, the adapter's refusal wins and the difference goes in your note.

## The models, as the pages stand

- `eleven_v4`: the most expressive model; 90+ languages, Arabic
  among them as `ar`. The models page gives 100,000 characters a
  request. [S1] The adapter keeps the lower 10,000 from the pricing
  page, so write scripts of 10,000 characters or fewer; a film script
  is a few hundred.
- `eleven_v4_turbo`: the real-time sibling of v4, 90+ languages; made
  for latency, so not for a finished film. [S1]
- `eleven_v3`: the earlier expressive model; 70+ languages, 5,000
  characters. [S1]
- `eleven_multilingual_v2`: 29 languages, the page lists Arabic with a UAE
  entry; 10,000 characters; described as the most stable on
  long forms and the better normaliser of numbers. [S1][S2]
- `eleven_flash_v2_5`: 32 languages, 40,000 characters, half the API
  price, made for real time; numbers are not normalised unless asked.
  [S1] Not for a finished film, and not a cheaper first pass (4db): timing
  is settled free from word counts and the slot plan.
- What the pages do not say: which model reads Gulf Arabic best, and
  how a voice's accent shifts between models. Decide free, from the dated
  listening notes and
  the attested-usage check (see the spoken-Arabic playbook); the first
  paid call is the delivery line. [judgment]

Re-read 2026-12-14 on the models page: the id list agrees with the
above (`eleven_v4`, `eleven_v4_turbo` 90+ languages; `eleven_v3` 70+;
`eleven_multilingual_v2`, `eleven_flash_v2_5`). The page now says the
Turbo models match the Flash ones apart from latency and recommends
Flash over Turbo in every use case. [S12803] Nothing here changes
for a finished film.

## Choosing

1. Default to `eleven_v4` for a brand voice that must sound alive:
   sell lines, a story, a testimonial read. [S1]
2. Use `eleven_multilingual_v2` when the script is long and flat in
   delivery, or holds many numbers, prices and dates, or when a v4
   take drifts in energy across a paragraph. [S1][S3]
3. Do not use `language_code` with `eleven_multilingual_v2`: the page
   says it is not supported there. With the others, send `ar` or `en`
   to fix the language of a mixed line. [S4]
4. A phone-call or live agent, not a film: Flash. A finished film:
   never Flash or Turbo; they trade polish for latency. [S12803]
5. A short line that carries a price, a phone number or a date: set
   the numbers as words in Arabic or English yourself, use v4 or
   multilingual v2, and read the transcript back. Do not rely on
   normalisation alone. Near alternative: `text_normalization: on`,
   which spells numbers but may spell them in the wrong register.
   [judgment]
6. Record the model, voice id, seed and settings in the `sound-pass`.
   A remake with another model is a new voice, not a repair.

## Settings

- Stability 0 to 1, default 0.5: low is more varied and more expressive,
  high is flatter and steadier. [S5] For a voice that must match across
  five lines, 0.5 to 0.7; for one long read, 0.6 to 0.8. [judgment]
- Similarity 0 to 1, default 0.75: how close to the stored voice. [S5]
  High values also reproduce flaws in a poor sample.
- Style, default 0: leave at 0; it adds delay and cost and raises
  instability. [S5][judgment]
- Speed 0.7 to 1.2, default 1.0; extreme values may harm quality. [S3]
  Stay within 0.9 to 1.1; past that, rewrite the line, not the speed.
  [judgment]
- Seed, 0 to 4,294,967,295: same seed and settings give the same take
  as a best effort, not a promise. [S4]
- Continuity: send `previous_text`, `next_text` or up to three
  `previous_request_ids` so a line made apart matches its neighbours;
  when both are sent the text is ignored. [S4]
- Text normalisation: `auto` by default; `on` forces numbers and
  currencies to be spelled out. [S4] Prefer to write numbers as words
  yourself in the script; it is the one sure way.

## Direction inside the text

- `eleven_v4` and `eleven_v3` take no SSML `<break>` tags. Pause with
  an ellipsis or a dash; a stronger pause comes from the cut, not
  the take. [S3]
- Audio tags in square brackets steer delivery, such as `[whispers]` or
  `[sighs]`; a tag can be read as a sound effect, so describe a voice
  quality, not a sound. [S3]
- Capitals add emphasis; use for one word a line at most. [S3][judgment]
- Names: v4 reads IPA wrapped in forward slashes in the text; a
  pronunciation dictionary can alias a brand name (up to 3 dictionaries
  to a request). [S3][S4] The page says IPA results still vary by voice
  and phrase: write the dictionary alias first and read the transcript on the
  delivery line; no paid test of the name alone. [S3]
- Words spoken that were meant as direction: a tag or a stage note can
  be spoken aloud; listen for it in the transcript check (see the
  generated-audio-faults framework).

## Gemini speech

Gemini speech arrives as 24 kHz source, not a broadcast master. Measure
its loudness and true peak before mastering (gemini speech-generation.md).

## Mini-example

A 22-second roastery film in English, five lines, one voice. Model
`eleven_v4`, stability 0.6, similarity 0.75, style 0, speed 1.0, seed
4410 kept for every line, `previous_text` and `next_text` sent. Two
lines drifted brighter than the rest: both were remade with the same
seed and the neighbours' request ids, and matched.

Guidance for marketers, not legal advice; check the primary source and note the
date read before acting.
