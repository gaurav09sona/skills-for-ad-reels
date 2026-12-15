# Peak ledger: showroom spots (invented)

Verified: 2026-12-13

Read for a client loudness note that asks for a gain. Method:
[peak ledger](../playbooks/make-the-sound-pass.md). A car showroom in
Sharjah has three online spots, each on separate voice, music and
effects stems. The platform sheet (written, via the buyer) names:
integrated -23.0 LUFS plus or minus 1, short-term maximum -18.0 LUFS,
true peak -1.0 dBTP.

The client writes: "Spot C is 4 dB quieter than B. Add 4 dB to C."
Spot C came as an MP3.

## 1. The table (measured on the exports)

| Spot | File | Integrated | Short-term max | True peak |
|---|---|---|---|---|
| A, 15 s | WAV | -23.2 | -19.5 | -3.1 |
| B, 30 s | WAV | -23.0 | -17.2 | -1.4 |
| C, 30 s | MP3 | -22.8 | -22.0 | -5.0 |

C is measured on a compressed file: ask for the lossless master
(encoder delay and overshoot); the C row is provisional until then.

## 2. The gain, run

`node scripts/peak-ledger.mjs gain -5 4 -1` prints: peak after gain
-1 dBTP; no limiter needed. The peak passes. The loudness does not:
integrated -22.8 + 4 = -18.8, which is 4.2 LU above the -23 plus 1
limit, and the short-term maximum lands on -18.0, the limit itself.

If the same +4 dB were asked of B: `gain -1.4 4 -1` prints peak after
gain 2.6 dBTP; limiter must supply 3.6 dB: re-mix at stem level, not a
repair. That is more than about 3 dB, so lower the music stem (B's
loudest, peak -5) and re-export; it is not a click to fix.

## 3. The worst case

B's stems peak at voice -6, music -5, effects -12.
`sum -6,-5,-12` prints worst-case stem sum 2.4 dBTP. The export reads
-1.4 because the peaks do not coincide, but B has no spare room: any
gain is paid for by the stems, and the voice stem alone (-6) would
have understated it.

## 4. Which measure

The sheet names the short-term maximum. B meets the integrated figure
(-23.0) and fails the short-term one (-17.2 against -18.0, by 0.8 LU).
An integrated-only argument is refused. The louder stretch is the
music-only outro, with no voice over it: remark it.

## 5. After the fix

Music stem down 1 dB in the last 6 s, re-exported. Line: re-measured
after the limit (limiter idle): B integrated -23.4, short-term max
-18.3, true peak -2.1. Passes all three.

## 6. Mono fold

B's music bed has a correlation of 0.6: `fold 0.6` prints mono fold
change -1 dB. The voice stem is centred (correlation 1: 0 dB). The
fold is from the script, not by eye.

## 7. The client's figure, recomputed

"4 dB quieter": by integrated, C is 0.2 LU louder than B; by
short-term maximum, C is 4.8 LU below B. The client is hearing B's
loud outro. B is the outlier.

## Verdict and the note sent

- A: passes, no change.
- B: fails the short-term maximum; fixed at the music stem, now passes.
- C: +4 dB declined, because the platform's integrated limit forbids
  it. Nearest alternative, in the same reply: lift C's voice 1.5 dB
  against its music, re-measure, and send the WAV so the figures are
  final.
