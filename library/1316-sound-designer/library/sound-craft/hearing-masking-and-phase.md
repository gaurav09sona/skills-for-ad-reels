# Hearing, masking and phase

Verified: 2026-12-13

Read when music hides a voice, when two microphones on one voice sound
hollow, when a mix "falls apart" in mono, or when a level that looks
right sounds wrong at a different volume. Levels and gaps are in
[levels, ducking and bands][levels-ducking-and-bands]; this file is
the reasoning under them. Numbers marked [judgment] are starting points.

## What a top practitioner holds

- The ear sorts sound into critical bands about 100 Hz wide below 500
  Hz and then widening; the Bark scale numbers them 1 to 24 [S6912].
  Two sounds in the same band compete; in different bands they add.
  Run here: Zwicker's approximation (recalled, [unverified]) gives
  about 100 Hz at 100 Hz, 160 Hz at 2 kHz, 300 Hz at 4 kHz.
- Loudness depends on frequency and on level. The equal-loudness
  contours are standardised in ISO 226:2003 [S6913]. At low volume the
  ear loses bass and the very top first, so a mix judged only loud is
  too thin when played quiet. [judgment] Judge at two levels.
- Masking: a louder sound hides a quieter one close to it in
  frequency; it also acts a little before and after in time, called
  pre-masking and post-masking [S6914]. Time figures differ by
  source and are not used here.
- Phase has two causes. A time delay between two copies of one sound
  makes comb filtering; flipping polarity inverts the wave and cancels
  it fully when the copies match [S6915]. They sound alike in mono and
  need different fixes.

## Method 1: find where music masks the voice

Rule: speech lives in the 1 to 4 kHz bands, and that is where music
must give way.

1. Take the music stem and the voice stem. Measure each in
   one-third-octave bands, 250 Hz to 8 kHz, over the speech windows.
2. List the voice-minus-music gap per band. Gap under 12 dB in a band
   from 1 to 4 kHz is a mask. [judgment]
3. Cut the music with one wide bell (Q 0.7) at 2 to 3 kHz, 3 to 4 dB,
   before touching its level. Re-measure.

Run here (invented 20 s signals, FFmpeg `equalizer`, scipy bands):
with music 12 LU under the voice overall, the gap per band was 11.0,
15.1, 15.7, 15.4 and 10.8 dB at 250, 500, 1k, 2k and 4k Hz. A
-4 dB bell at 2.5 kHz, Q 0.7 raised the 2k gap to 19.0 dB and the 4k
gap to 13.4 dB for a music loudness change of only -1.7 LU. The 250 Hz
band stayed at 11 dB, so a second cut there (a low shelf or a
high-pass at 120 Hz on the music) closes it.

Start: bell 3 to 4 dB, Q 0.7, centre 2.5 kHz. Depart: for an Arabic
voice with strong emphatic consonants the energy sits lower; look at
the voice spectrum and centre the cut under its 2 to 3 kHz peak.
Trap: dipping the music so far that it sounds hollow alone. Check the
music alone at the end.

## Method 2: line up two microphones on one voice

A lavalier and a boom on one speaker arrive at different times; mixed
together they comb. Delay is distance over the speed of sound; at
about 343 m/s, 1.2 m is 3.5 ms, which is 168 samples at 48 kHz.
Arithmetic. The first null of a comb is 1 / (2 x delay): 3.5 ms
puts it near 143 Hz, then every odd multiple.

1. Duplicate both tracks; cross-correlate the two (scipy
   `signal.correlate`). The peak lag is the offset.
2. Run here: a 0.35 ms (17 sample) offset was found at 17 samples,
   0.354 ms. Precision is one sample, 21 microseconds at 48 kHz.
3. Shift the early track later by that many samples (FFmpeg
   `adelay`, in samples with `adelay=17S|17S` style, or the DAW
   nudge) and sum.
4. Check: the aligned sum was +6.0 dB over one mic; the unaligned
   sum only +2.6 dB, and its first null sat at 1.41 kHz for that
   0.35 ms offset.

Start: align when offset is under 10 ms and both mics hear the same
voice. Depart: over about 30 ms the ear hears a separate echo and
alignment is not the cure; mute one mic. [judgment] Trap: aligning a
lav to a boom and then moving the lav in the edit; re-measure after
every move of one track.

## Method 3: polarity and mono

- A polarity-flipped copy sums to silence. Run here: an identical
  pair read a phase correlation of 1.0 on FFmpeg `aphasemeter`; a
  flipped pair read -1.0 for most frames (silent frames read +1, so
  read the median or the lowest 5%, not the mean).
- Mono collapse is a delivery risk: phones, some venue systems and
  smart speakers sum to mono. Fold the mix, listen, and measure the
  loudness change with the fold of the peak ledger
  ([make the sound-pass](../../playbooks/make-the-sound-pass.md)).
- Start: stereo width tools never push correlation below 0 for long.
  Depart: a deliberately wide cinematic pad may dip; keep the voice
  and the logo cue in the centre. Trap: judging a mix only on
  headphones, where cancellation hides.

## Choosing

- Two mics on one speaker, same room: align (method 2). Different
  rooms or a late ADR line: do not align, match room instead
  ([dialogue premix](dialogue-premix.md)).
- Music hides voice: carve first, duck second, lower third. A
  music-led spot with one line may skip the carve and duck 8 to 10 dB.
- Hollow voice and one mic only: not a phase fault; check proximity
  and room, [spectral repair](spectral-repair-and-restoration.md).
- Mono-critical delivery (venue speaker, phone ad): fold-test and keep
  the voice mono.

## Hand-in line and gate

"Masking check: gap per band in the 1 to 4 kHz range, before and
after the carve. Alignment: offset in samples, sum change in dB. Mono
fold: loudness change in dB." The gate: every 1 to 4 kHz band 12 dB or
more under the voice in speech, or the reason it is not.

Sources: [S6912][S6913][S6914][S6915]. Guidance for sound craft; it
makes no claim of certification.

[levels-ducking-and-bands]: ../../frameworks/levels-ducking-and-bands.md
