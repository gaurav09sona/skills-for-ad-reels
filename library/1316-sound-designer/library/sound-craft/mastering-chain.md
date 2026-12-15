# Mastering chain for streaming, social and broadcast

Verified: 2026-12-13

Read when a finished mix must be set to a loudness and peak target for
a platform, a broadcaster or a client's "make it louder" note. The
destination numbers by platform are in video-editing
[loudness standards](../../../video-editing/loudness-standards.md) and
[levels, ducking and bands][levels-ducking-and-bands]; the gain and
peak arithmetic is in the Peak ledger section of
[make the sound-pass](../../playbooks/make-the-sound-pass.md). This file is
the chain and the order, with what each step costs. Plugin settings are
in [plugin chains](plugin-chains.md).

## What a top practitioner holds

- Loudness and peak are separate. Integrated loudness (LUFS) is the
  average over the programme; true peak (dBTP) is the highest value of
  the reconstructed wave. The EBU target for programmes is -23.0 LUFS
  with a true peak no higher than -1 dBTP [S6900]. The 2023 text read
  on 2026-12-14 allows plus or minus 1.0 LU only where the target is
  not practically reachable (live), and 0.2 LU for meter error
  [S12800]; the earlier 0.5 LU reading is not in that text.
  BS.1770-5 (11/2023), "In force", defines the measure; BS.1770-4 is
  superseded [S6901] [S40204].
- Loudness range is the spread of short-term loudness: the 10th to the
  95th percentile with a -20 LU relative gate [S6903]. A spot of 30 s
  has little range to measure; a film has plenty.
- Platforms turn loud masters down. Spotify normalises to -14 LUFS to
  the ITU standard and applies negative gain to louder masters, which
  lowers level without adding distortion [S6906]. A master hotter than
  the target buys no loudness, only squashed dynamics. [judgment]
- The ceiling a streamer asks for depends on its codec: Netflix asks
  for a true peak of -2 dBFS on a 2.0 music-and-effects submix [S6943].
- The headroom rule: the loudness reachable by gain alone is the
  true-peak ceiling minus the programme's peak-to-loudness ratio (PLR,
  true peak minus integrated loudness). A voice with PLR 16.5 dB under
  a -1.5 dBTP ceiling tops out near -18 LUFS before a limiter acts.
  Arithmetic; confirmed below.

## The chain, in order

1. Measure the mix: integrated LUFS, short-term maximum, LRA, true
   peak, PLR. Write them down; they are the "before".
2. Fix the tone only if the mix needs it: a low-cut at 30 to 40 Hz for
   rumble, a 1 to 2 dB broad tilt, nothing narrow. Mastering
   corrects; it does not mix.
3. Bus compression only for glue: 1.5:1 to 2:1, attack 30 ms, release
   auto or 200 ms, no more than 2 dB of reduction. [judgment]
4. Limiter last: ceiling set by the destination, lookahead 1 to 5 ms,
   release 50 to 100 ms. Gain into it no more than 4 to 6 dB for a
   dialogue-led piece; more is distortion you can hear on a phone.
   [judgment]
5. Dither only when reducing bit depth (24 to 16 bit). Sample-rate
   conversion before the limiter, not after.
6. Measure again with the same meter. Compare: loudness within 0.5 LU of
   the target, true peak under the ceiling, LRA kept.
7. Encode, decode, measure once more: lossy encoding raises the true peak.

## Runs here

All on an invented 30 s speech-like signal, PLR 16.2 dB, -22.1 LUFS,
true peak -5.6 dBTP; FFmpeg 6.1.1 `loudnorm`, `alimiter`,
`ebur128=peak=true`, pyloudnorm 0.2 and LAME at 64 and 128 kbps.

- Gain alone to -16 LUFS: +6.2 dB, sample peak +0.2 dBFS (over full
  scale). A limiter is needed.
- `alimiter limit=0.794` (-2 dBFS), release 50 ms: loudness -16.8
  LUFS, true peak -1.6 dBTP: the true peak sat 0.4 dB above the
  sample ceiling. Set the ceiling 0.5 dB under what the destination
  needs.
- `loudnorm I=-16 TP=-1.5`, one pass: -16.9 LUFS, TP -1.5; two passes
  with the measured values and `linear=true`: -16.6 LUFS, TP -1.4.
  The target was not reached because of the headroom rule: PLR 16.5
  under a -1.5 ceiling. With TP -1.0: -16.6 (one pass) and -16.4 (two
  passes), TP -1.0. Read the printed `target_offset` and the result.
- Lossy encode: the limited file at -1.6 dBTP became -1.2 dBTP after a
  128 kbps stereo MP3 and +0.1 dBTP after 64 kbps mono; loudness moved
  0.3 to 0.5 LU. A compressor at 4:1 with 0.5 ms attack ahead of the
  limiter gave -16.0 LUFS and -1.9 dBTP, and the 64 kbps mono file
  came back at -1.3 dBTP. Leave 1 to 2 dB of room for the codec.

## Choosing

- A limiter fits a spot that must hit a loudness target (-14 or -16
  LUFS) without clipping; light compression first fits a voice with PLR
  over 14 dB; neither fits a film for a cinema or a broadcast with a
  dialogue-anchored spec, where the mix itself carries the range.
- Two-pass `loudnorm` with `linear=true` fits a file you must not
  change dynamically (a measured mix, a voice-over); one pass fits a
  batch of quick social cuts; a manual gain and a limiter fits a
  mix that must keep its character.
- A -1 dBTP ceiling fits a master delivered lossless; -2 dBTP or
  lower fits anything that will be re-encoded at 128 kbps or less.
- Loudness matching to a competitor's reel fits a client note;
  it does not justify squashing a film's range.

## Worked example, invented

Wahat Fitness Studio (fictional): a 30 s Instagram film, voice and
music, measured -19.4 LUFS, true peak -3.1 dBTP, PLR 16.3.

- Target -14 LUFS (the client's feed,
  [loudness standards](../../../video-editing/loudness-standards.md)): gain
  +5.4 dB puts the peak at +2.3 dBTP. The ceiling is -2 dBTP (the feed
  re-encodes), so the limiter must take 4.3 dB at the highest peak; a
  2 dB compressor stage goes first to keep the voice natural.
- Result -14.2 LUFS, -2.1 dBTP, PLR 12.1; the ledger notes a lossy
  encode may add up to 1.7 dB (the 64 kbps mono run above).
- The client asks for "louder than the other gym"; the answer shows
  the platform turns a louder master down.

## Hand-in and gate

Hand in: before and after table (integrated, short-term maximum, LRA,
true peak, PLR), the chain with settings, the decode check. Gate:
loudness within 0.5 LU of the destination target; true peak under the
destination ceiling after a decode; no limiter reduction over 6 dB
without a note; the same meter before and after.

Sources: [S6900][S6901][S6903][S6906][S6943]. Guidance for sound craft
only; it makes no claim of compliance with a platform or broadcaster.

[levels-ducking-and-bands]: ../../frameworks/levels-ducking-and-bands.md
