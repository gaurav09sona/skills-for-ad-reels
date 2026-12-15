# Synthesis, open synths and sample sources

Verified: 2026-12-13

Read when a sound has to be made rather than found: a UI tick, a
success chime, a riser, a logo sting, a pad, a texture. It sits beside
[effects vocabulary][effects-vocabulary] (what to call and layer),
[music sources](music-sources.md) (what may be used) and the shared
[music-led and synthesised sound][mlss].
The agent has no synthesiser to play, so it writes the sound as code or
as a patch sheet for a person.

## What a top practitioner holds

- Three families make most sounds: subtractive (a rich wave, then a
  filter), FM (one oscillator bends another's pitch to make bell and
  metal tones) and sample-based (a recording played and shaped). A
  designer picks by the sound wanted, not by the instrument owned.
- A UI sound is short, and its envelope is its character: an attack of
  1 to 5 ms sounds like a click, 20 to 50 ms like a swell. [judgment]
- Pitch carries meaning: a rise reads as success or opening, a fall as
  error or closing; the interval of a perfect fifth (700 cents in
  equal temperament) reads as resolved. [judgment]
- A sound under 0.4 s cannot take an integrated loudness: the
  loudness gate works in 400 ms blocks [S6902]. Set UI sounds by peak
  and by ear on a phone speaker.

## Method: write a sound as code

Run here (numpy, librosa 0.11): a two-operator FM voice, `sin(2 pi f t +
index x env x sin(2 pi f ratio t))`, with an attack and an exponential
decay.

- Tick: 1,760 Hz carrier, ratio 2, index 1.5, attack 2 ms, decay 25 ms,
  120 ms long; spectral centroid 2,603 Hz.
- Success: a 784 Hz note then a 1,175 Hz note, index 1.0; the pair is 700.5
  cents apart (a fifth); 370 ms; centroid 1,540 Hz.
- Error: 220 Hz, ratio 1.5, index 3.0, decay 120 ms; centroid 390 Hz.

All were normalised to -6 dBFS peak. The centroid is the brightness
check: a tick under 2 kHz sounds dull on a phone, and an error above 600
Hz stops sounding like an error. [judgment]

Start: set the three numbers above, listen on a phone speaker, then
change one number at a time. Depart: a brand tied to a maqam sets the
pitches from its steps ([UAE angle](../../uae.md)), not from equal
temperament. Trap: raising the index until the sound turns harsh; a
phone speaker folds highs into noise.

## Open synths and languages (what each is, as read)

- Surge XT: a synthesiser released from a commercial one under the GPL-3
  licence and improved by a developer group [S6931].
- Cardinal: a modular-synth plugin whose included modules are open
  source and GPLv3+ compatible, and whose binary must be GPLv3+ [S6935].
- VCV Rack 2 Free: a modular synth, free, open source, community support;
  paid modules are separate [S6934].
- Vital: a wavetable synth with free and paid tiers; the paid tiers are
  not open [S6933].
- Helm: a free, cross-platform polyphonic synthesiser as standalone or
  plugin; the site marks it beta [S6932].
- SuperCollider: a language and server for sound synthesis kept by a
  community project [S6936]; Faust: a compiler that turns a signal
  description into C++, WebAssembly, Rust and other targets [S6945].
- None of these was run here: no audio device or display exists on the
  build host. They are listed so a person can choose and a patch sheet can
  name a real tool. Their licences matter for sounds only when you ship
  the program; a rendered sound is yours to use. [judgment]

## Sample sources

Free libraries and their licences are in [music sources](music-sources.md).
Recording your own is in [field recording](field-recording.md).
The repository's effects library and its licences are in the engine's
`external/sound-effects` notes ([tools](../../tools.md)).

## Choosing

- Code (FM or noise filters) fits a UI tick, a click, a riser and a
  tone; an open synth with a person fits a pad, a sonic logo or a melodic
  sting; a recorded sample fits anything that must sound physical
  (a pour, a hinge, a cloth).
- A generated effect ([effects vocabulary][effects-vocabulary]) fits a
  fast sketch; code fits a sound that must be exact and repeatable;
  neither fits a sound that must carry a mark in law (see
  [brand sound system](../../playbooks/brand-sound-system.md)).
- A Gulf or maqam colour fits a person with the right instrument;
  not a default patch.

## Worked example, invented

Wahat Fitness Studio's app (fictional) needs three sounds: a tap, a
"workout saved" and a missed-booking warning.

- Tap: the tick above, centroid 2.6 kHz.
- Saved: the fifth pair, 784 to 1,175 Hz, 370 ms.
- Warning: the 220 Hz error, 300 ms, never above the saved sound by more
  than 3 dB peak. [judgment]
- Rule in the sound pass: all three at -6 dBFS peak, 48 kHz, 24-bit
  WAV, no tail over 400 ms; checked on a phone speaker and earbuds.

## Hand-in and gate

Hand in: the code or patch sheet, the numbers, the peak and centroid,
the playback check, the licence line for any tool shipped. Gate: each
sound under 400 ms or its loudness set by ear with a note; peak at the
stated figure; heard on a phone speaker; no unlicensed sample inside.

Sources: [S6902][S6931][S6932][S6933][S6934][S6935][S6936][S6945].

[mlss]: ../../../video-editing/music-led-and-synthesised-sound.md

[effects-vocabulary]: ../../frameworks/effects-vocabulary.md
