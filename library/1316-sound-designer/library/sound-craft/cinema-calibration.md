# Cinema calibration: from digital level to what the room plays

Verified: 2026-12-14

Read when a cinema trailer, a pre-show spot or a film will be mixed or
checked for a cinema, when a venue asks "how loud will it be", or when
a mix moves between a desk and a screen. The ceilings the distributor
sets (Leq(m) figures) and the trailer craft are in
[trailer and theatrical sound][trailer-and-theatrical-sound] and
[cinema trailer sound](../../playbooks/cinema-trailer-sound.md). This file
adds the arithmetic that joins the digital number to sound pressure, the
test signal, and the check a cinema technician runs. The standards that
define it are paywalled and were not read; every figure from them is
marked.

## What a top practitioner holds

- Calibration makes a number mean a sound. In a calibrated room a
  fixed digital test level plays at a fixed sound pressure, so a
  mixer on any stage hears the same loudness for the same number.
- The reference commonly stated: pink noise at -20 dBFS RMS on each
  screen channel plays at 85 dB SPL, C-weighted, at the mix position.
  [unverified] (the standard is paywalled; confirm with the stage's
  calibration sheet). The same reference is behind streaming practice:
  Netflix states a 2.0 submix peak of -2 dBFS as "+18 dB over a reference
  of -20 dBFS" [S6943], which is the same -20 dBFS reference.
- Arithmetic: SPL at the mix position = 85 + (RMS in dBFS + 20) for a
  broadband signal. A voice at -27 dBFS RMS plays near 78 dBC; a peak
  at 0 dBFS is 20 dB over the reference, 105 dB. [unverified] (the same
  reference). The room's offsets for the surround arrays and the
  low-frequency channel differ and are on the stage's sheet.
- The distributor's cap (the Leq(m) figure in the trailer file) is
  a ceiling on the whole piece in a calibrated room; the 85 dB is the
  reference, not a ceiling. Do not swap them.

## Method 1: make a test signal and check it

Run here (FFmpeg 6.1.1 `anoisesrc`, numpy): a 20 s pink noise was
generated and measured. Its RMS was -20.2 dBFS at the generator's
amplitude 0.5; scaled by +0.2 dB it read -20.0 dBFS RMS, with a peak of
-6.7 dBFS. Command:

```
ffmpeg -f lavfi -i anoisesrc=color=pink:amplitude=0.5:duration=20 \
  -c:a pcm_s24le pink.wav
```

Then scale to -20.0 dBFS RMS by measurement (never by trusting the
generator's number). The agent hands this file, per channel, to a
technician. It does not replace the stage's own calibration signal,
which is band-limited and comes with its meter procedure. [judgment]

## Method 2: read the stage's calibration sheet

Ask for: date, the reference signal, the level per channel, the
weighting and meter settings, the offsets for surrounds and low-frequency
channel, and the date of the last check. Write the date on the
sound-pass. A trailer mixed in a room with no sheet is an unconfirmed
mix.

## Method 3: translate a desk level for a client

A client asks "is -14 LUFS loud for the cinema?". Answer by
arithmetic: -14 LUFS integrated is 6 dB above the reference's -20 level;
in a calibrated room it plays about 91 dB, which is over the 82 or 85 dB
caps the trailer file names. [unverified] Send the piece to the stage
with the distributor's cap and mix to it; do not turn a streaming
master up for a screen.

## Choosing

- The stage's own calibration fits any cinema deliverable; a measured
  pink-noise file from the agent fits a sanity check and a hand-over to a
  technician; neither fits a venue screen with no calibrated room.
- A desk with no calibration fits a rough mix only; give the loudness
  in LUFS and the true peak, and say the room was not calibrated.
- A phone-speaker check fits a social spot, never a cinema piece.

## Worked example, invented

A 30 s pre-show spot for a fictional mall cinema, mixed at a stage
with a sheet dated 2026-12-01.

- Distributor cap: 82 dB Leq(m) "confirm current" (from the trailer
  file).
- Mix: dialogue at -27 dBFS RMS (about 78 dBC), music under it by
  12 dB, the logo hit peaking at -6 dBFS (99 dBC) by the arithmetic.
- Check: Leq(m) measured on the stage's meter; the sheet's date is on
  the pass; the file is delivered at the stage's reference.

## Hand-in and gate

Hand in: the calibration sheet (date, signals, levels, offsets), the
distributor's cap and its source, the measured Leq(m) of the mix, the
true peak. Gate: sheet on file and dated; cap named with the word
"confirm"; no streaming master delivered as a cinema master.

Guidance for sound craft only; no claim of compliance with a standard.

Sources: [S6943].

[trailer-and-theatrical-sound]: ../../frameworks/trailer-and-theatrical-sound.md
