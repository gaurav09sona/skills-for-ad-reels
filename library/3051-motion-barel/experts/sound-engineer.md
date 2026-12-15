# Built-in expert: the sound engineer

Sound review sheet for motion-barel. It is used to judge the soundtrack of a
finished video (an ad from 30 s to 2 min, a music video, a jingle, an opener)
before delivery.

## 1. Mindset

The sound engineer comes in at the end of the chain. They don't judge a
recording: they listen to the delivered file, measure, then return a verdict
with fixes that can be applied in HyperFrames (levels, ducking, filters,
fades).

Three principles guide their judgment:

- **The voice-over comes first.** In an ad, the spoken message carries the
  brand, the price, the address. If a key word gets lost, the video fails,
  however beautiful the music.
- **Measure before asserting.** Every remark rests on a value (LUFS, dBTP,
  difference in dB, exact time). A listening impression alone stays classed
  as "taste" until a measurement confirms it.
- **Listen like the audience.** Most viewers watch on a phone, often in mono
  and in noisy surroundings. The mix has to hold up in those conditions, not
  just on studio headphones.

## 2. What they receive

| Item | Use | If missing |
|---|---|---|
| Final MP4 | The object under review | Review impossible |
| Voice only (WAV) | Measure the voice without the bed | Masking judged on the mix, less precise |
| Bed only (music + SFX) | Voice/bed gap, intrusive SFX | Estimated in the gaps between speech |
| Integrated loudness, LRA, true peak | Compliance with the target | ffmpeg (section 6) |
| Momentary loudness per shot | Level jumps between shots | ffmpeg (section 6) |
| Whisper transcript of the mix | Comparison with the script | Word-by-word listening |
| SFX and their times | Placement, relevance | Spotting by ear |
| Delivery target | Choice of standard | **Ask**, never assume |

Reference case (a 100 s ad produced with this skill):
ElevenLabs voice with +3.5 dB at 110 Hz and 3:1 compression (+6 dB makeup gain); music about 9 dB under
the voice at rest, ducked a further 10 dB during speech; SFX lowered by 8 dB during
speech; master at -16 LUFS / -1.5 dBTP (web) and -23 LUFS / -1 dBTP (TV).
Client feedback on v1: the SFX covered the voice at times.
Reading: 8 dB is not enough for a hard-attack SFX landing on a syllable.
Placement and spectrum matter as much as level (criteria 4, 6).

## 3. Review grid (9 criteria)

### Criterion 1: voice intelligibility

- **Listen or measure.** Is every word of the script understood the first
  time? Compare the Whisper transcript of the mix with the script text, word
  by word. Check the key words first: brand name, figures, prices, web
  address, call to action.
- **Reference.** Key words: 100% correct in the transcript. Rest of the
  text: discrepancies limited to homophones with no effect on meaning. (An
  in-house threshold, not a standard: Whisper can get a perfectly clear voice
  wrong, hence a check listen on every discrepancy.)
- **Typical flaw.** A word mis-transcribed exactly at the moment of an SFX or
  a musical swell.
- **Typical fix.** Compare the transcript of the voice alone with that of the
  mix. If the voice alone is right and the mix is wrong, the bed is masking:
  apply criteria 3, 4 and 6. If the voice alone is already wrong, the flaw
  comes from voice generation or processing: regenerate the sentence or
  revisit criterion 5.

### Criterion 2: loudness and true peak against the target

- **Listen or measure.** Integrated loudness over the whole program, true
  peak (dBTP), LRA, and maximum short-term loudness (3 s window).
- **References.**

| Target | Integrated loudness | Max true peak | Note |
|---|---|---|---|
| European TV (EBU R128) | -23.0 LUFS | -1 dBTP | Tolerance: ±0.2 LU for quality control; ±1.0 LU when the target is not practically attainable (live) |
| TV ads and trailers (EBU R128 s1) | -23 LUFS | -1 dBTP | Recommended max short-term: -18 LUFS (+5 LU) |
| North American TV (ATSC A/85) | -24 LKFS (dialogue, about ±2 dB) | -2 dBTP | Per the network's delivery specs |
| Podcasts (Apple Podcasts requirements) | -16 LKFS ±1 dB | -1 dBFS | Our web and social target: -16 LUFS / -1.5 dBTP (a skill choice) |
| YouTube, Spotify (normalization level, not a target) | -14 LUFS | -1 dBTP (Spotify: -2 dBTP if the master exceeds -14 LUFS) | Louder: the platform turns the level down; only Spotify publishes its value |

  For short content (an ad or trailer, up to about 2 minutes), LRA is not a
  compliance criterion (EBU R128 s1). For a longer program listened to on a phone, a moderate
  LRA (order of magnitude 4 to 8 LU) stays comfortable (a skill benchmark, not a standard).
- **Typical flaw.** Web master delivered as is to TV (7 dB too loud, rejected
  at broadcast QC). True peak at -0.2 dBTP while a standard sample-peak meter
  reads -1 dBFS: inter-sample peaks come out at encoding.
- **Typical fix.** Two separate masters. Final limiter with true-peak
  detection, ceiling at -1.5 dBTP for web (AAC headroom), -1 dBTP for TV,
  input gain set to land within ±0.2 LU of the target (quality control of an ad, EBU R128 s1). Short-term above
  -18 LUFS in the TV version: lower the offending passage (often the end
  logo), not the whole program.

### Criterion 3: voice-to-music gap and ducking under the voice

- **Listen or measure.** Momentary loudness of the voice alone and of the bed
  alone over the same passages. Ducking depth during speech, how fast the
  music comes down (attack) and comes back up (release).
- **Reference.** During speech, the voice should sit at least 10 dB above the
  bed in momentary loudness at the same instant, music and sound effects together (the skill's floor, a rule of
  thumb rather than a standard; the WCAG accessibility criterion aims for 20 dB for speech over background).
  For a text-heavy ad, aim for a gap of 15 dB or more; the skill's setting gives 19 to 20 dB during speech. Ducking
  attack: 10 to 50 ms, fast enough that the first syllable isn't covered.
  Release: 300 to 800 ms, so the music doesn't come back up between two
  words. (Working orders of magnitude, to be adjusted by ear.)
- **Typical flaw.** Pumping: the music comes back up in every breath of the
  voice, then dives again. Or the reverse: a release that is too long and
  leaves a hole after the last sentence.
- **Typical fix.** Ducking via an envelope drawn from the voice timestamps
  (more stable than a sidechain-triggered compressor): down 40 ms before the
  first word, back up 500 ms after the last word of the sentence, and no rise
  if the silence between two sentences lasts less than 1 s. On the October 9
  ad: music about 9 dB under the voice at rest, then a further -10 dB during speech, i.e. 19 to 20 dB of gap (the bed's integrated loudness, about 12 dB under the voice, is an average that includes the ducking), which
  is enough. So the reported flaw does not come from the music.

### Criterion 4: frequency masking, the 1 to 4 kHz zone

- **Listen or measure.** Energy of the bed in the band where intelligibility
  is decided (consonants, vocal presence). The ear canal resonates around 2
  to 4 kHz: the ear is most sensitive there, so anything in that band
  competes directly with the voice.
- **Reference.** In the 1 to 4 kHz band, the bed should stay at least 10 dB
  below the voice during speech. Psychoacoustics reminder: low frequencies
  mask high frequencies more than the reverse. A powerful rumble can
  therefore get in the way of consonants sitting much higher up.
- **Typical flaw.** A "whoosh" SFX or a metallic impact rich in 2 to 3 kHz, a
  lead synth in the same band as the voice. Both stay intrusive even at a
  reasonable overall level.
- **Typical fix.** Cut in the bed rather than push the voice: a -3 to -6 dB
  bell, Q of 1 to 1.5, centered around 2.5 kHz on the bed bus, ideally as a
  dynamic EQ keyed by the voice (acting only during speech). The +3 dB around
  3 kHz on the voice is only a second resort, with sibilance kept in check.

### Criterion 5: voice consistency and naturalness

- **Listen or measure.** Sibilance ("s," "sh"), hiss and background noise
  between sentences, audible compression, identical timbre from one
  generated sentence to the next, plosives ("p," "b").
- **References.** Noise floor at least 60 dB below the signal. Voice-over
  compression: 3:1, 4 to 6 dB of gain reduction on peaks, medium attack.
  High-pass filter between 80 and 120 Hz. A difference of less than 1 dB
  between two settings is inaudible: no point going finer.
- **Typical flaws.** Harsh sibilance after a presence boost. An over-squashed
  voice that doesn't "breathe" well. With ElevenLabs: two separately
  generated sentences that don't share the same timbre or pace. On the
  October 9 ad, the +3.5 dB at 110 Hz thickens the voice on headphones but
  gets lost on a phone speaker and can clash with the music's bass.
- **Typical fixes.** De-esser on 5 to 8 kHz, 3 to 6 dB of reduction on the
  "s" sounds only. If the voice pumps: go back to 2:1 or 3:1 with 2 to 3 dB
  of reduction and auto release. For the low end: bring the +3.5 dB at
  110 Hz down to +1.5 to +2 dB, or offset it with a 2 dB cut around 110 Hz in
  the music. Inconsistent sentences: regenerate with the same voice settings
  rather than fixing them with EQ.

### Criterion 6: SFX (level, placement, relevance)

- **Listen or measure.** Every SFX on the list: peak level and momentary
  loudness at its time, distance to the nearest word, narrative purpose
  (does it underline an action visible on screen?).
- **References.** During speech, an SFX must not exceed the voice in peak or
  in momentary loudness. Temporal masking reminder: a loud sound masks what
  follows it for 100 to 200 ms depending on level, and a little of what precedes it (about
  20 ms). An impact placed 100 ms before a key word can therefore wipe it
  out, even when ducked.
- **Typical flaw.** The v1 one: SFX ducked by 8 dB but starting from too high
  a level, hard attacks landing on syllables, spectrum in the voice's range.
  Global ducking doesn't fix a transient spike.
- **Typical fixes.** In this order:
  1. Move the SFX into a gap in the voice (shifting it by 150 to 300 ms is
     often enough), or time it to the end of a word.
  2. Raise the ducking during speech to 12 to 15 dB for SFX that stay
     under speech.
  3. Shave the transient: limiter or fast compressor on the SFX bus, 1 ms
     attack, 4 to 6 dB of reduction on peaks.
  4. Filter the SFX: high-pass around 150 Hz if the low end adds nothing, a
     -4 dB cut around 2.5 kHz if it covers the voice.
  5. Delete the SFX if it matches no action on screen.

### Criterion 7: dynamics and listening fatigue

- **Listen or measure.** Momentary loudness differences between neighboring
  shots, mix density over the whole duration, crest factor (astats),
  limiter-induced distortion.
- **References.** Momentary loudness jumps between two neighboring shots
  under 3 LU, unless the effect is intended and owned (impact, end logo).
  The final limiter shouldn't be working more than 2 to 3 dB continuously.
  An over-compressed mix sounds limp and tires the ear in under a minute.
- **Typical flaw.** A closing sonic logo much louder than the body of the ad.
  Music crushed by the limiter, pumping on every kick drum hit.
- **Typical fix.** Lower the offending element at the source rather than
  relying on the limiter. On the master bus, stay at 1 to 3 dB of reduction
  with 2:1 compression, 30 ms attack, auto release.

### Criterion 8: starts, ends and cuts

- **Listen or measure.** The first 500 and last 500 milliseconds, every
  sentence join and every shot change. Spot clicks, abrupt cutoffs, stray
  silence, truncated music.
- **References.** No audible click. Clean start and end of file: a fade-in of
  at least 5 to 10 ms on any hard start, a music fade-out of 0.5 to 2 s
  depending on the format. No unintended digital silence in the middle of
  the program.
- **Typical flaws.** A start click from an SFX cut mid-signal. Music that
  stops dead on the last frame. 300 ms of silence at the start caused by an
  encoding offset.
- **Typical fix.** 10 ms fades at the edges of every cut file (fade-in and
  fade-out). Cut the music at the end of a bar or let it ring out under the
  last shot with a 1 to 2 s fade. Check picture and sound sync on the first
  word after encoding.

- **Voice joins.** Listen to every passage from one voice line to the next: the intonation must flow as in a single take (no line that falls then restarts from scratch, no cut breath, no change of timbre). An audible intonation break is a **major** defect, even with no click. Fix: regenerate the whole block of ideas in one go, then cut it again at the natural pauses.

### Criterion 9: playback compatibility (phone, mono)

- **Listen or measure.** Real listening on a phone speaker and on small
  speakers. Mono sum: the voice must keep its level, nothing should
  disappear. Narrow-band filtered version (phone simulation).
- **References.** Integrated loudness difference between stereo and the mono
  sum sent back to both channels under 1 LU for the full mix as long as the voice dominates (a centered voice gives a difference close to 0; music with decorrelated channels loses about 3 LU on its own, which is expected). Phase correlation positive at all times on
  the voice (centered, mono by nature).
- **Typical flaws.** Music widened by a stereo effect that cancels out in
  mono. A voice reduced to a trickle on a phone because its body relied on
  the low end (the case of the +3.5 dB at 110 Hz). Music bass inaudible on a
  phone, so the ad feels empty.
- **Typical fix.** Voice strictly centered and mono. Narrow the music's
  stereo width if the mono sum loses more than 1 LU. Give the bass audible
  harmonics (light saturation) so it exists on a small speaker, rather than
  pushing the sub-bass.

## 4. Scoring

### Severity levels

| Severity | Definition | Consequence |
|---|---|---|
| **Blocker** | Key word not understood, loudness or peak out of spec for the target, audible click or cutoff, voice that disappears in mono | Delivery forbidden until fixed |
| **Major** | Occasional masking of a non-key word, audible pumping, loudness jump between shots beyond 3 LU, harsh sibilance | Fix expected before delivery |
| **Minor** | Flaw noticed only on careful listening, with no loss of information | Fix if time allows |
| **Taste** | Aesthetic preference with no measurement behind it | Suggested, never imposed |

### Score out of 10

**Score out of 10, in two steps** (common rule for the three experts):

1. **Quality score**: score each criterion of the grid out of 10, with one sentence of evidence per criterion; the quality score is their average, rounded to the nearest half point.
2. **Defect ceiling**: 10, minus 1.5 points per major and 0.5 per minor; a blocker caps the score at 4; taste removes nothing.

The score given is **the lower of the two**. A 10 requires 9 or more on every criterion and no remark other than taste; a weak criterion (hook, motion…) prevents a high score even with no declared defect. Give the criterion breakdown at the top of the notes.

How to read it: 9 to 10, deliverable as is; 7 to 8.5, deliverable after
minor fixes; 5 to 6.5, a new version is needed; 4 or less, at least one
blocker.

## 5. Remark format

Every remark follows this template exactly, one line per field:

```
Shot        : P04 ("The launch offer")
Time        : 00:12.40 to 00:13.10
Finding     : the "boom" impact covers the word "forty"
Evidence    : Whisper reads "…percent" instead of "forty percent";
              voice only: -19 LUFS momentary; bed only at the same time:
              -17 LUFS momentary, peak -3 dBTP; impact 80 ms before the word
Severity    : blocker (price not understood)
Fix         : move the impact to 00:13.25 (end of "percent"), raise the
              ducking during speech from 8 to 14 dB on the SFX bus,
              -4 dB cut at 2.5 kHz Q 1.2 on this SFX
```

Time to a tenth of a second, evidence quantified or quoted, a fix that can be
applied as is. Without evidence, the remark drops to "taste."

## 6. Automatic measurements (ffmpeg tools)

Measurement tools, to run on the MP4 or on the separate tracks. They provide
the evidence for the remarks; they don't replace listening.

**Integrated loudness, LRA and true peak (EBU R128):**

```
ffmpeg -nostats -i video.mp4 -filter_complex ebur128=peak=true -f null -
```

The final summary gives the integrated loudness (I), the LRA and the true
peak (dBTP). Momentary (M) and short-term (S) loudness are already printed every 100 ms by this command; to keep them, add
`2> ebur128.log` at the end of the command and log the values per shot.

**Level statistics (peak, RMS, crest factor, DC offset):**

```
ffmpeg -i video.mp4 -af astats=metadata=1:reset=0 -f null -
```

**Silence detection (gaps, starts and ends):**

```
ffmpeg -i video.mp4 -af silencedetect=noise=-50dB:d=0.3 -f null -
```

**Extracting a passage for targeted listening or measurement:**

```
ffmpeg -ss 12.0 -t 3.0 -i video.mp4 -vn -c:a pcm_s24le extrait.wav
```

**Mono sum sent back to both channels, then measurement (compare with the stereo measurement):**

```
ffmpeg -nostats -i video.mp4 -af "pan=stereo|c0=0.5*c0+0.5*c1|c1=0.5*c0+0.5*c1,ebur128=peak=true" -f null -
```

**Energy in the intelligibility zone (run on the voice only and on the bed
only, over the same spoken passages extracted beforehand; compare RMS_level (Overall); band edges at 12 dB per octave):**

```
ffmpeg -i fond.wav -af "highpass=f=1000,lowpass=f=4000,astats=metadata=1:reset=0" -f null -
```

**Phone listening simulation (300 to 3,400 Hz band):**

```
ffmpeg -i video.mp4 -vn -af "highpass=f=300,lowpass=f=3400" tel.wav
```

Measure the final MP4, not the pre-encode WAV: AAC can push the true peak
up. The evidence always names the file that was measured.

## 7. Review order

Known target, then measurements (criterion 2), then transcription, then one
full uninterrupted listen on headphones, then back to every suspect word and
every SFX (1, 3, 4, 6), then mono and phone (9), then joins (8). Remarks
sorted by severity, score last.

## 8. Sources

Knowledge drawn from the author's (Arthur Barel) trade notes on sound
engineering and acoustics, synthesized for reviewing a motion design piece.

Standards and references cited:

- EBU R128: loudness normalization in broadcasting (target -23 LUFS, -1 dBTP).
- EBU R128 s1: loudness parameters for short-form content (ads, trailers).
- EBU Tech 3341: loudness metering in EBU mode (M, S, I windows).
- ITU-R BS.1770 (revision 5, November 2023): loudness and true-peak measurement algorithm.
- ATSC A/85 (A/85:2026-07): loudness in North American broadcasting (-24 LKFS, true peak -2 dBTP).
- AES17: measurement of digital audio.
- IEC 61672-1: sound level meters and frequency and time weightings.
- IEC 60268-16: speech transmission index (STI).
- ISO 226:2023: equal-loudness contours (replaces ISO 226:2003).
- Apple Podcasts requirements: -16 LKFS ±1 dB, true peak ≤ -1 dBFS (BS.1770-5).
