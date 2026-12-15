# Dialogue premix: level, tone, room, then the stem

Verified: 2026-12-13

Read when a film or spot has several voice sources (production
lines, ADR, a voice-over, a generated voice) that must sound like one
person in one place before music and effects are added. It sits between
[repair dialogue][repair-dialogue] and [mix the piece][mix-the-piece].
Space arithmetic is in
[mix space and buses](mix-space-and-buses.md);
reasons for the cuts are in
[hearing, masking and phase](hearing-masking-and-phase.md).

**Trigger:** the voice jumps in level, tone or room between lines.
**Inputs:** repaired voice tracks, ADR, room tone, cut, sound-pass.
**Output:** one dialogue stem at a stated level, with its figures.

## What a top practitioner holds

- A premix is done in a fixed order: edit and fades, clip gain, tone,
  room and noise match, dynamics, then the stem. Reversing it (a
  compressor first) makes the compressor do the job of a hand.
- Clip gain beats a leveller. Run here (five invented 5 s lines, loudness
  -28.4, -34.8, -25.4, -31.0 and -36.4 LUFS, a spread of 11.0 LU):
  FFmpeg `dynaudnorm` (f=250, g=15) brought the spread to 3.2 LU;
  `speechnorm` (e=6) to 5.3 LU and a peak of -0.4 dBFS; a clip gain
  per line, set from the measured loudness, to 0.0 LU. Levellers
  also lift the room noise in pauses and change breath; clip gain
  does not.
- A voice has a distance. Close sounds dry, bright and low in
  reflections; far sounds quieter, duller and wetter. All lines of one
  scene share one distance unless the picture changes it.
- Speech must be consistent in short-term loudness within 3 LU across
  a film. [judgment] (See [levels][levels-ducking-and-bands].)

## Steps

1. Edit: fades 5 to 20 ms at every cut; room tone under every gap so
   there is no digital silence. Digital silence is the tell that a cut
   was made.
2. Clip gain: measure each line's loudness (EBU R128 meter; the 3 s
   short-term window, [S6902]); set each line's gain to the scene's
   target, within 1 LU of the others. Do not clip-gain across a
   breath so that it lifts.
3. Tone: high-pass at 80 Hz (male) or 100 Hz (female) to clear rumble;
   cut mud 200 to 400 Hz by 2 to 3 dB if boxy; add presence 2 to 4 kHz
   by 1 to 3 dB; tame sibilants at 5 to 8 kHz with a de-esser or a
   narrow cut. [judgment] Arabic sibilants (the sad and shin sounds)
   run hot on a bright microphone; listen for them at phone volume.
4. Match the room: for each source other than the hero, set an equaliser
   to its curve, then lay on the hero's reverb by send. Read the hero
   room's RT60 from a word tail with the Schroeder method; set the
   return's decay to it; pre-delay from the distance. A close lav
   in a large hall gets 0 to 10 ms pre-delay and a small send.
   [judgment]
5. Match the noise floor: lay the scene room tone under every line
   until the floors are within 3 dB. [judgment]
6. Dynamics: compress 2:1 to 3:1, attack 10 to 30 ms, release 100 to
   200 ms, 3 to 6 dB of gain reduction at the loudest words. A faster
   attack on loud peaks only if the loudness-to-peak ratio is above
   about 16 dB. [judgment] A limiter is not used on a premix; it
   lives on the master.
7. Print the dialogue stem at a stated level (the voice about -14 to
   -15 LUFS for a -14 LUFS social mix, or the broadcaster's
   figure) and write its peak, loudness and range to the pass.

## Method: the three-number match

For two sources that must sound alike (a lav line and its ADR):

- Loudness: within 1 LU.
- Spectrum: the one-third-octave curves within 3 dB from 200 Hz to
  6 kHz. [judgment]
- Floor and tail: floors within 3 dB; RT60 of tails within 0.1 s.
  [judgment]

Run the measure with the same scripts used elsewhere (loudness with a
BS.1770 meter, bands with scipy; see
[audio open tools](audio-open-tools.md)).

Start: all three within the limits before any creative EQ. Depart: a
flashback or a phone call is meant to sound different; set the
difference deliberately and note it. Trap: matching the ADR to the
production line by EQ alone when the production line is the problem.

## Choosing

- Clip gain fits any film with many lines and a person's ears; a
  leveller fits a long interview or a webinar where hand work costs
  more than the job; neither fits a generated voice, which is already
  even.
- Reverb match fits scenes shot in a real room; a dry mix fits a
  voice-over, a studio presenter and a spot.
- A de-esser fits a bright, close voice; a narrow cut fits one or two
  hot words; neither fits a voice that is already dull.

## Worked example, invented

Hatta Honey House, a 90 s film: the founder on location, the beekeeper
in a shed, and an ADR line for the founder.

- Loudness before: founder -27.2, beekeeper -33.5, ADR -24.1 LUFS.
  Clip gain sets all three to -24.0: +3.2, +9.5 and -0.1 dB.
- The shed's tail reads 0.45 s; the founder's outdoor line 0.15 s. The
  beekeeper keeps its room; the ADR gets a 0.15 s room and the scene's
  wind bed at the founder's floor.
- Floors after: -52, -51 and -52 dBFS, within 3 dB.
- Compression 2.5:1, attack 20 ms, release 150 ms, 4 dB at the
  loudest word; dialogue stem printed at -15 LUFS, peak -4.1 dBFS.

## Hand-in check and gate

Hand in: per-line loudness before and after; the three-number match
for each pair; the dialogue stem's loudness, peak and range;
the list of deliberate differences. Gate: line-to-line spread within
3 LU; every pair inside the three limits; no digital silence in a gap;
heard on a phone speaker and on headphones.

Sources: [S6902]. Guidance for sound craft only.

[repair-dialogue]: ../../playbooks/repair-dialogue.md
[mix-the-piece]: ../../playbooks/mix-the-piece.md
[levels-ducking-and-bands]: ../../frameworks/levels-ducking-and-bands.md
