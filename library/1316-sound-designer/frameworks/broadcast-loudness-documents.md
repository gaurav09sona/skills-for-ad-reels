# Broadcast loudness documents (EBU)

Read when a master goes to a broadcaster, a radio station, a stream or
a venue that names EBU R 128, and when a sound is measured on more than
two channels. The numbers are read from the EBU pages on 2026-12-14.
A UAE station's own delivery sheet overrides every line; whether a
given UAE station follows EBU is not confirmed. [unverified]
Destination table: [levels](levels-ducking-and-bands.md).

## Numbers first

- R 128 (2023): programme loudness -23.0 LUFS, plus or minus 0.5 LU;
  plus or minus 1.0 LU only where that is not practical, such as a
  live programme; QC tools add 0.2 LU for measurement error. True peak
  at most -1 dBTP, meter tolerance 0.3 dB. [S35000]
- R 128 s1, short form (adverts, promos): -23.0 LUFS, short-term
  loudness at most -18.0 LUFS (+5.0 LU on the relative scale) with a
  +0.2 LU QC tolerance; -1 dBTP with 0.3 dB; no loudness range, as
  there are too few 3-second values. Measure the whole mix, never the
  speech alone. [S35001]
- A lower programme target is allowed on purpose and must be flagged,
  so nobody lifts it. [S35001]
- R 128 s2, streaming: stream the programme unchanged at -23.0 LUFS
  with correct loudness metadata; where the broadcaster controls the
  dynamics itself the interim distribution level is -20.0 to -16.0
  LUFS, returning to -23.0 when phones give enough headroom. [S35002]
- R 128 s3, radio: produce and exchange at -23.0 LUFS and -1 dBTP;
  distribute at -23.0 by default; a different distribution level
  sits within -20.0 to -16.0 LUFS; digital paths use the full
  headroom of Tech 3344. [S35003]

## Dialogue loudness and multichannel

- R 128 s4 (cinematic content, not feature-film production advice):
  the loudness-to-dialogue ratio (LDR) is programme loudness minus
  dialogue loudness and should not exceed 5 LU. Inside 5 LU change
  nothing; never lift dialogue to match the programme (LDR 0). [S35004]
- Where to measure dialogue: a dialogue stem or pre-mix if there is
  one; for 5.1 the centre channel; for stereo the complete mix. [S35004]
- Anchor normalisation puts dialogue at -23.0 LUFS; with LDR of 5 LU
  or less the programme then reaches -18.0 LUFS at most. [S35004]
- Channel weights (ITU-R BS.1770-5): left, right, centre 1.00; left
  and right surround 1.41 (+1.5 dB); LFE not counted. For placed
  channels or objects the weight is 1.41 where azimuth is 60 to 120
  degrees and elevation is under 30 degrees; every other position
  1.00. [S35009] A side-placed effect therefore reads 1.5 dB louder
  than the same effect in front.

## Room matching and show monitoring

- Reference listening level: -23 LUFS mono pink noise, 500 to 2000 Hz,
  raised on each speaker to 73 dBC SPL (slow, at the listening
  position, ear height). Rooms of 125 to 250 m3. Any two channels
  within 1 dB, front pairs within 0.5 dB; LFE reproduced +10 dB in
  band. [S35005]
- A control room is allowed a lower level than a mixing room; keep
  one repeatable monitor gain, so the ear learns the target. [S35005]
- A show expected to be loud and lively: raise the monitor gain 1 to
  2 dB for that show, so excitement does not carry the mix past the
  tolerance. Comfort zone about +3 / -5 LU round the target. [S35005]

## Dialnorm and the peak ceiling

- Loudness metadata must show the true programme loudness. A dialnorm
  of -27 (the Dolby Digital factory default) or -31 (the lowest) on
  an external file suggests nobody set it, or it was set to sound
  louder: discard it and measure again. [S35005]
- Dialnorm names dialogue loudness only if the file was
  anchor-normalised; otherwise it is the whole programme. [S35005]
- Re-broadcast and data reduction need a lower ceiling than -1 dBTP:
  -2 dBTP for MPEG-1 Layer II and Dolby AC-3, through an end-stage
  limiter before the encoder; lower again at low bit rates. [S35005]
  [S35006]
- The AC-3 RF-mode decoder peaks at -4 dBTP; the -2 dBTP limiter
  stays, as the codec protects itself. [S35006]
- Distribution never changes a programme's dynamics unless needed to
  avoid overload. [S35006]

## Choosing

- Spot, short form: -23.0, -18.0 short-term, -1 dBTP; re-encoded on
  the way: -2 dBTP.
- Stereo and 5.1 of one spot: measure both; the 5.1 surround weight
  can make a side effect the loudest event.
- A file with dialnorm -27 and no sheet: measure, set it, say so.

## Failure modes

- Reading the speech only for a spot. Whole mix, always.
- Taking -1 dBTP as the ceiling for a station that re-encodes.
- Calling the 73 dBC level "the" cinema level; it is a broadcast room.
