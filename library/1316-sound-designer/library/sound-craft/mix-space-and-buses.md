# Mix space, buses and automation

Verified: 2026-12-13

Read when a voice sounds pasted on, when a reverb smears speech, when a
film mix needs a bus map for stems, or when rides and fades are asked
for. Level numbers are in
[levels, ducking and bands](../../frameworks/levels-ducking-and-bands.md); the
whole-mix steps are in [mix the piece](../../playbooks/mix-the-piece.md).
The tail and delay arithmetic runs in `scripts/mix-space.mjs`.

## What a top practitioner holds

- Space is four numbers: pre-delay (the gap before the first
  reflection, in ms), decay (RT60, the time for the tail to fall 60 dB),
  damping (how fast the highs die) and send level. Everything else
  (early reflections, diffusion, size) is a way to set those four.
- The tail is measured, not guessed. Run here: a synthetic impulse
  response of known decay was measured with Schroeder backward
  integration, reading 5 dB to 25 dB down and tripling the time.
  Set RT60 0.4, 0.6 and 1.2 s read 0.40, 0.60 and 1.19 s. Use the same
  method on a recorded clap or a gunshot-free word end to read a
  location, then match it ([dialogue premix](dialogue-premix.md)).
- A send puts a copy through the reverb and adds it; an insert replaces
  the signal. Space goes on a send so the dry voice keeps its clarity
  and one reverb serves several sources, which also makes them sit in
  one room.

## Method 1: set a reverb on speech

Rule: the tail must have fallen out of the way before the next word.

1. Choose the room from the picture: a small room 0.3 to 0.6 s, a
   plate 1.0 to 1.8 s for music and a sonic logo, a hall over 2 s
   only for a sustained music or title moment. [judgment]
2. Pre-delay 15 to 30 ms for speech: it keeps consonants clear of the
   first reflection. For a bright, forward spot use 0 to 10 ms.
   [judgment]
3. Filter the return: high-pass at 200 to 300 Hz so the tail adds no
   mud, low-pass at 6 to 8 kHz so it adds no hiss. [judgment]
4. Set the send so the return sits 18 to 24 dB under the dry voice;
   raise until you first hear it, then drop 2 to 3 dB. [judgment]
5. Check the fit with the script (below): the tail at the start of
   the next line should be at least 25 dB under the voice. [judgment]

Start: room 0.5 s, pre-delay 20 ms, send -20 dB. Depart: Arabic
lines with long vowels and doubled consonants smear sooner; shorten
the decay by a quarter and raise the high-pass to 300 Hz.
Trap: reverb on the whole voice stem when only the last word needs a
tail: automate the send for the last word of a line (a "throw").

Convolution in FFmpeg: `afir` convolves with a second input as the
impulse response. Run here on FFmpeg 6.1.1: the unit-energy test IR
came out 37 dB under the dry voice (wet peak 0.008), because the IR
is normalised; the `irnorm` option in the current manual [S6905] is
not in 6.1.1. Check `ffmpeg -h filter=afir` on your build, and set the
wet level by measurement, not by the option list. Also, `dry` there is
an input gain; `dry=0` silences the output.

## Method 2: delay times from tempo

Delay time in ms is 60000 / BPM x the note length (quarter = 1,
eighth = 0.5, dotted eighth = 0.75, sixteenth = 0.25). At 100 BPM a
quarter is 600 ms, a dotted eighth 450 ms. A delay that repeats on the
beat disappears into the music; off the grid it sounds like an error.
Start: dotted eighth, three repeats, feedback so each repeat is 8 to
10 dB lower, low-passed at 4 kHz. [judgment] Trap: a delay tail on
speech that lands on the next word: mute it for the length of the next
line, or cut the feedback.

## Method 3: bus map

Standing layout for a spot or a film (stems named in
[stems and hand-off](../../playbooks/stems-and-hand-off.md)):

- Dialogue bus: voice-over, then ADR, then production lines. One
  compressor and one equaliser on the bus for glue, never a limiter.
- Music bus: all cues, with the duck key coming from the dialogue bus.
- Effects bus: hits, whooshes, Foley.
- Ambience bus: beds and room tone, low-passed below the voice.
- Return buses: room, plate, delay, each fed by sends and labelled by
  decay.
- Master: sum, a final limiter set from
  [mastering chain](mastering-chain.md), meters. Stems are printed from
  the buses before the master limiter.

Gain staging: peaks on buses about -6 dBFS so the master has headroom;
trims, not the master, move loudness. [judgment] Trap: ducking applied
on the master, which pumps the dialogue.

## Method 4: automation and fades

- Order: clip gain on the edit, then insert chain, then fader, then
  sends. Ride level before the compressor so the compressor gets an
  even input. [judgment]
- Rides: phrase-level ±2 to 3 dB to even a delivery; bigger moves are
  an edit or a re-take. [judgment]
- Edit fades: 5 to 20 ms at every cut to prevent clicks; 1 to 3 frames
  for a dialogue crossfade. [judgment]
- Music in and out: 1 to 2 s fade for a bed, a 0.5 s fade on a hit
  tail, never a flat cut except on a beat.
- Crossfade shape: use a constant-power shape between unrelated
  sounds, linear between two copies of the same sound.
  [judgment]
- Write automation in "touch" for a pass; return to "read" before the
  render.

## Choosing

- Convolution (a recorded space) fits a scene that must sound like a
  real place; an algorithmic reverb fits a spot where the space is a
  texture and needs fast tuning. Neither fits a VO read in a booth for a
  radio spot: use a short room or none.
- Send reverb fits a voice and music sharing a space; an insert fits a
  single effect sound that must change character.
- A delay fits a tagline or a reveal on the beat; a reverb fits a held
  word; neither fits a line with a price or number.
- A rich bus map fits a film with stems for dubbing; a spot of one voice
  and one bed needs two buses and one return.

## Worked example, invented

Hatta Honey House, a 30 s film at 100 BPM (invented). Voice-over
lines end 0.4 s before the next. Room 0.5 s, pre-delay 20 ms, send
-20 dB.

```
node scripts/mix-space.mjs tail 0.5 0.4 -20 0.02
```

The script reports the tail at the next line start. At -20 dB send and
0.5 s decay the tail at 0.4 s is -20 - 60 x 0.38 / 0.5 = -65.6 dB,
far under the 25 dB limit, so the room can be longer. At RT60 1.4 s the
tail is -36 dB, still inside; the plate stays only on the last line.

## Hand-in and gate

Hand in: bus map, per return RT60, pre-delay, send level, the measured
tail-at-next-line figure, and the fade list. Gate: every return's tail
is 25 dB or more under the dry voice when the next line starts, or the
line is marked a throw; stems print from buses with no master limiter.

Sources: [S6905][S6915]. Guidance for sound craft only.
