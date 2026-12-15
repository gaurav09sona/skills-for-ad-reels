# Mix the piece

Read when balancing speech, music and effects and setting loudness.

**Trigger:** voice, effects and music are placed on the locked cut.
**Inputs:** the `sound-pass` so far; the platform's loudness and peak
from [platform-specs](../../platform-specs/SKILL.md); the loudness
detail in [video-editing](../../video-editing/SKILL.md).
**Output:** the `mix` section: platform, target and measured
loudness, true peak, voice gap, duck, method; and the `stems`.

## Steps

1. Take the target per destination from its written specification;
   without one, record the default used as an assumption (social:
   about -14 LUFS, -1 dBTP). Done when each destination has a line.
2. Level the voice lines to one loudness; set the voice stem. Done when
   short-term loudness of speech varies by at most 3 LU.
3. Add the bed, then effects, at the gaps of the levels framework.
   ([levels](../frameworks/levels-ducking-and-bands.md))
4. Duck the music from the speech windows: depth 6 to 12 dB, default 8;
   join windows under 0.6 s; low cut 150 Hz in speech.
5. Carve 3 dB at 2 to 4 kHz on music; check masking by stem gaps.
6. Limit, then set loudness with two passes; export. Done when the
   exported file is measured, not the timeline.
7. Check: voice gap in speech is 12 dB or more; true peak at or under
   the ceiling; the limiter works no more than 3 dB at the peaks; the
   mono fold drops loudness by 3 LU or less.
8. Export stems at -6 dBFS peak or lower; one stem per role (voice,
   music, effects, bed).

## Decision points

- Off the target by under 1 LU: change the final gain. More: revisit
  the mix.
- A limiter above 3 dB: lower the voice start level.
- Two destinations with targets more than a few LU apart (broadcast and
  social): separate mixes from the stems.
- The voice gap under 12 dB: lower music first, then carve, then
  duck deeper.

## When the piece is sound alone, or has wide dynamics

A film made of sound with no speech bed, judged on craft, is not
squashed to the speech rules.

- Integrated loudness about -16 LUFS; loudness range 10 LU or more
  kept (the speech rule of 15 LU or under does not apply with no
  speech to lose); true peak -1 dBTP or lower. [judgment]
- Quiet floor below -60 dBFS in the quiet passages: measure the
  room tone between the moments and record the floor.
- Mono fold-down: sum L and R. Correlation stays positive across
  the piece and the whisper or centre line loses under 3 dB when
  summed; put the key line in the centre.
- Any request for -9 LUFS is declined: the platform lowers a loud
  file and a squash removes the craft. Mix once, fit each network
  to its own profile (`packages/delivery-profiles`).
- Phone speaker and earphone listens are on the `not checked` list.

## Choosing

- Speech-led spot or film for phones: the default steps above, -14
  LUFS, 12 dB gap. Fits most briefs; does not fit broadcast or cinema,
  which take their own sheet (levels framework, "Loudness by
  destination").
- Music-led piece with one spoken line: gap 8 to 10 dB, duck 6 dB,
  because the music is the message. Does not fit a piece whose line
  carries a price or a name: that line wins, 12 dB.
- Sound-alone craft piece: the wide-dynamics section. Does not fit
  anything that must survive a phone speaker.
- Two destinations: mix once from stems per destination, never
  re-limit one master. A near alternative, one master with a
  loudness-normalising host, fails because hosts differ and some
  apply nothing. [S12802]
- Limiter work over 3 dB: fix the voice start level, not the limiter.
  Ducking deeper instead buries the music and pumps.

## Failure modes

- Judging by the timeline meter.
- Music swell at the end that sets the short-term maximum.
- A fade that buries the last word: hold the voice, then fade.
- A claim that the mix "meets the standard": give the measured values.

**Effort:** 30 to 60 minutes.
