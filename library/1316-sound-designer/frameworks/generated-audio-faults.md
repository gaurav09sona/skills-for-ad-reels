# Generated audio faults

Verified: 2026-12-07

Read to name a fault heard or measured in generated speech, effects or
music, and to pick the cure. The cure is a remake with a changed input
before it is a repair in the edit; a repair is allowed only for a fault
you can fix without changing the sound's character. Cost of a remake
is the generation specialist's to estimate, inside the signed plan.

## Speech

- **A word wrong, dropped or added.** Detect: speech-to-text on the
  take against the script. Cure: simplify the sentence, respell the
  word, remake the one line with the same seed and the neighbours'
  request ids. [S4]
- **A tag or stage direction is spoken.** Detect: transcript. Cure:
  remove the bracketed text, or describe a voice quality; remake. [S3]
- **A brand name or place mispronounced.** Detect: listen to the name
  alone; transcript spelling. Cure: pronunciation dictionary alias,
  IPA in slashes for v4, or a respelling; settle it in the dictionary
  before the line, with no paid test of the name alone. [S3][S4]
- **A number read digit by digit or in the wrong form.** Cure: write
  it in words; set normalisation `on` only as a back-up. [S3][S4]
- **Drift: energy, pitch or accent changes across lines.** Cure: same
  model, voice, seed and settings; pass previous and next request ids;
  raise stability by 0.1. [S4][S5]
- **Wrong language or accent in a mixed line.** Cure: set
  `language_code` (not on multilingual v2); split the line; change the
  voice. [S4]
- **Rushed end or clipped last consonant.** Cure: add a closing word
  or a full stop and ellipsis; trim; remake.
- **Mouth noise, a click or a breath at the start.** Cure: trim in the
  edit; a fade of 2 to 3 frames; keep the first breath only if it is
  right.
- **Metallic or robotic sheen on a long line.** Cure: break the line;
  a different model (try `eleven_multilingual_v2`); lower speed
  extremes. [S1][S3]
- **Takes differ in loudness by more than 2 LU.** Cure: level each line
  to the voice target before the bus.
- **Voice will vanish.** A default voice is replaced on 2026-12-31 and
  stops working after it; a community voice can be withdrawn after
  its notice period. Cure: use an Infinity or a cloned or designed
  voice with consent; keep a copy of every approved take. [S12]

## Effects

- **Clipping or a harsh top on bells and whistles.** Cure: SFX v3;
  lower the level 3 dB; low-pass at 12 kHz. [S1]
- **A count not obeyed ("four taps").** Cure: make one tap, repeat in
  the edit. [S6]
- **Music or voices appear in the effect.** Cure: remove the words
  that invite them; ask for "no music, no voice". [judgment]
- **A loop with a seam.** Cure: `loop` true; crossfade 2 s apart; a
  seam is audible after 8 s of repeat. [S6][judgment]
- **A long tail that blurs the picture.** Cure: ask "dry"; cut at the
  last frame of the event.

## Music

- **Vocals when none wanted.** Cure: `force_instrumental`. [S9]
- **Tempo not the one asked.** Cure: measure and record; conform the
  cut to the measured grid (see [beat grid](beat-grid-and-sync.md)).
- **A swell or a drop at the wrong frame.** Cure: a composition plan
  with section durations; with v2 and v2.5 they are enforced. [S9]
- **Dense mids that bury the voice.** Cure: a sparser prompt; one 3 dB
  carve; then duck.
- **A hard stop.** Cure: ask for an ending; fade 15 to 45 frames.
- **A familiar tune.** Cure: change the prompt; never ship a piece a
  listener can name.

## Choosing

- A speech fault: change the input first (script, number as words,
  name alias), then the setting, then the model. A model swap is a
  new voice, so it fits only when the fault is the model's (long
  flat reads, numbers).
- A music fault (vocals in a spoken spot, dense mids): re-prompt
  sparser and set instrumental; EQ cannot fix a dense bed.
- An effect with a hidden voice or music: remake with a shorter,
  plainer prompt; do not mask it in the mix.
- A seed repeat to fix a fault: fits only when the same input is
  kept; a changed script gives a new take whatever the seed.

## What to check first when a result is bad

1. Is the input the problem: script, name, number, prompt? Fix it.
2. Same model, voice and seed as the neighbours? Match them.
3. A different model or voice, only then.
4. Edit repair last, and only a trim, a fade or a level.

Guidance for marketers, not legal advice; check the primary source and note the
date read before acting.
