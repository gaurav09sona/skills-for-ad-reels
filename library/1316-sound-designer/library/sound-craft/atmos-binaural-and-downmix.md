# Atmos beds and objects, binaural cues and downmix checks

Verified: 2026-12-14

Read when a deliverable names Dolby Atmos, 5.1, "immersive", "binaural"
or "headphone mix", or when a surround mix must fold to stereo. The
format overview is in
[spatial and delivery formats][spatial-and-delivery-formats]; cinema
levels are in [cinema calibration](cinema-calibration.md). This file adds
the detail: what a bed and an object are, how a binaural cue is built,
and the downmix arithmetic, with runs. The agent has no Atmos
renderer; it specifies, measures and hands over.

## What a top practitioner holds

- A bed is a fixed-channel mix (the basic Atmos bed is 7.1.2: ten
  channels); an object is a mono source with position metadata that the
  renderer places for the room at playback. The Renderer guide (version
  3.0, 2018) describes a 7.1.2 bed and up to 118 mono objects, so 128
  channels in all [S6941]. Later releases may differ; read the
  current guide before quoting limits. [unverified]
- Loudness of an Atmos master is measured on a 5.1 re-render of the
  full mix, not on the objects [S6941].
- Headphones get a binaural render. It has four modes, Off, Near, Mid and
  Far, set per bed channel or object; they act as the virtual distance
  from the head and are stored as program-level metadata in the master
  [S6942]. Mid is the neutral default; a dialogue object or the logo
  stays Near or Mid so it keeps its clarity. [judgment]
- Masters are ADM BWF files or IMF with an IAB track [S6944]; Netflix
  packages immersive sound with the IAB Level 0 plug-in
  and a 6-channel or stereo track beside it [S6943].

## Method 1: a binaural cue in code

Two cues place a sound to the side: the interaural time difference
(ITD) and level difference (ILD). Run here (numpy, scipy): a 60-degree
right source was built with a 0.5 ms delay and 0.5 gain plus a 3 kHz
low-pass on the left ear. A cross-correlation then read an ITD of 0.54
ms and an ILD of 7.8 dB.

- It shows the cues exist and can be measured. It is not a binaural
  render: a real one uses head-related transfer functions. FFmpeg
  `sofalizer` renders from a SOFA file [S6905]; none was available, so
  it was not run.
- Use: a quick hand-over note for a person ("ITD 0.5 ms, ILD 6 to 8 dB
  at 60 degrees"); never as a delivered mix.

## Method 2: fold surround to stereo and measure

The usual fold gives the centre and surround channels 0.707 (-3 dB).
FFmpeg:

```
amerge=inputs=6,pan=stereo|FL=FL+0.707*FC+0.707*BL|FR=FR+0.707*FC+0.707*BR
```

The low-frequency channel is dropped in this fold. [judgment] Run here
on six invented speech-like channels (LFE silent): the folded stereo
read 6.0 dB louder than one channel, and its true peak was -6.6 dBTP.
The 6 dB comes from two ears and three uncorrelated sources per ear: a
fold of a loud surround mix can clip or exceed the stereo target, so
always measure it.

Rule: after every fold, measure integrated loudness and true peak, listen
for dialogue and for phase (see
[hearing, masking and phase](hearing-masking-and-phase.md)), and keep the
dialogue in the centre.

Start: Lo/Ro fold with 0.707. Depart: a delivery spec that names a
different fold (an Lt/Rt matrix, or a broadcaster's coefficients) wins.
Trap: delivering the stereo fold without re-checking dialogue
intelligibility; surround ambience can mask a fold.

## Method 3: stereo from an object mix

Ask the renderer for a stereo re-render, then compare it with the
bed-only fold. A cue that only works with height (a plane overhead)
needs a stereo equivalent: pan and filter by hand.

## Choosing

- Stereo fits social, phone, web and venue screens; a mono-safe stereo
  is the default ([phone playback](../../frameworks/phone-playback.md)).
- 5.1 fits a broadcaster or a cinema spec that asks for it; Atmos fits
  a premium streamer or a cinema that names it, with a binaural check.
- Binaural fits a headphone-first product (a podcast, an app, a game
  trailer) that supports it; it does not fit a venue speaker.
- An object fits one moving sound (a drone, a plane) or a dialogue
  line that must stay locked; a bed fits ambience and music.
- Nothing here fits a spot with no spec: deliver stereo and say so.

## Worked example, invented

Hatta Honey House's 90 s film for a hotel lobby screen and a streaming
channel that asks for 5.1 plus stereo.

- 5.1 master: dialogue centre, music L R and surrounds, ambience
  surrounds.
- Fold: 0.707 on centre and surrounds; measured +5.6 LU against the
  stereo target, so the stereo master is trimmed 5.6 dB and checked
  for true peak under -2 dBTP.
- Lobby screen: stereo only, mono-checked; no Atmos.

## Hand-in and gate

Hand in: the format list, the fold formula, loudness and true peak of
each deliverable, the binaural mode per object if Atmos, the check
that dialogue is centred. Gate: each format measured against its own
spec; fold within the stereo target; the delivery spec named and
read; limits quoted only with their source version.

Sources: [S6905][S6941][S6942][S6943][S6944].

[spatial-and-delivery-formats]: ../../frameworks/spatial-and-delivery-formats.md
