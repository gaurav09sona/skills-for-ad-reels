# Podcast and audiobook chain: record, clean, level, encode, deliver

Verified: 2026-12-14

Read when a client wants a podcast, an audio series, a spoken
newsletter, a brand talk show or an audiobook chapter produced or
checked. Voice casting and direction are in
[cast a brand voice](../../playbooks/cast-a-brand-voice.md) and
[direct a voice take][direct-a-voice-take]; the radio and audio-spot
route is [radio and audio spot][radio-and-audio-spot]; the dialogue
order is [dialogue premix](dialogue-premix.md). This file is the
spoken-word chain for a feed, with measured numbers.

**Trigger:** a spoken-word episode or chapter is to be published to a
feed or a store.
**Inputs:** the raw tracks (one per speaker), the signed script or
outline, the show's loudness and format choice.
**Output:** a mastered episode file, the encode, the metadata and a check
sheet.

## What a top practitioner holds

- Spoken word is judged on consistency: level, tone and room from
  episode to episode. A listener in a car or a lift hears the quietest
  speaker.
- The platform sets a few rules; the rest is the show's. Apple Podcasts
  asks for a stereo source for WAV and FLAC (a mono source goes in as
  two identical channels) and accepts mono MP3; for MP3 it lists mono
  32 kbps at 44.1 kHz and 96 to 128 kbps at 44.1 or 48 kHz, stereo 64
  kbps at 44.1 kHz and 128 to 256 kbps at 44.1 or 48 kHz [S6907].
  Its page gives no loudness figure [S6907]; common show
  targets (about -16 LUFS stereo, -19 LUFS mono) are recalled, not read.
  [unverified]
- A mono file is measured differently from the same sound as stereo.
  Run here (an invented 30 s voice): the mono file read -22.1 LUFS; the
  same signal as a dual-mono stereo file read -19.1 LUFS, 3.0 LU
  higher. FFmpeg `loudnorm` has a `dual_mono` option for this: it read
  -19.23 with it and -22.23 without [S6905]. A mono podcast played on
  stereo is louder than its mono reading, so set the target with that in
  mind.
- Lossy encoding raises the true peak (see
  [mastering chain](mastering-chain.md)): at 128 kbps stereo
  +0.4 dB and at 64 kbps mono +1.7 dB on the invented voice. Leave
  1 to 2 dB under the ceiling.

## Steps

1. Record: one track per speaker, 48 kHz, 24-bit, peaks near -12 dBFS.
   Remote guests: each records locally; the host records a backup.
2. Edit: remove false starts, long pauses over 1.5 s to 0.6 s, filler
   words only where they hurt; fades 5 to 20 ms; room tone under every
   cut. Never remove breaths so far the speech sounds clipped.
3. Clean per track ([repair dialogue][repair-dialogue]): high-pass 80 Hz,
   denoise within 12 dB, de-ess.
4. Level per track: clip gain to a common loudness per speaker (within
   2 LU), then compress 3:1 with 3 to 6 dB reduction, then a gate or
   expander for cross-talk only if bleed is audible. [judgment]
5. Music: intro and outro under the voice with 12 to 18 dB of gap
   ([levels](../../frameworks/levels-ducking-and-bands.md)).
6. Master: loudness target by show, true peak -1.5 dBTP before encode,
   limiter last; two-pass `loudnorm` if you are matching a target
   exactly; check LRA.
7. Encode: MP3 or AAC at the platform's range; decode and re-measure.
8. Metadata: title, show, episode, date, artwork, chapters; for a
   broadcast-wave master, [file metadata](file-metadata.md).
9. Listen: phone speaker, earbuds, car if you can.

## Run here: the chain on a voice with PLR 16.2 dB

- Gain only to -16 LUFS: needs +6.2 dB, the sample peak went to +0.2
  dBFS; a limiter at -2 dBFS gave -16.8 LUFS, -1.6 dBTP.
- Adding a 4:1 compressor with a 0.5 ms attack before the limiter gave
  -16.0 LUFS and -1.9 dBTP; the 64 kbps mono MP3 decoded to -1.3 dBTP.
- Conclusion: the compressor is not decoration; it is what lets a
  conversational voice reach -16 without a hard limit. [judgment]

## Choosing

- Mono fits a single-voice show for a small file and a phone or a car; a
  stereo mix fits music-led shows or a spatial sound; neither fits a show
  that uses a binaural or Atmos master
  ([Atmos and binaural][atmos-binaural-and-downmix]).
- Per-speaker leveling fits an interview with a loud host and a quiet
  guest; a whole-file leveller fits a monologue.
- A show with a Dolby Atmos master needs an ADM BWF or an IMF with a
  binaural setting per object [S6944]; no feed asks for it by default.
- Never choose a loudness target because a competitor sounds louder;
  the player normalises where it can.

## Worked example, invented

Wahat Fitness Studio (fictional) starts "Ten minutes with the coach", a
weekly show, one host, one guest, remote.

- Targets: -16 LUFS stereo, true peak -1.5 dBTP, MP3 128 kbps stereo
  44.1 kHz in Apple's range [S6907].
- Per-track clip gain: host -22.4, guest -26.0 LUFS: guest +3.6 dB to match
  the host within 1 LU.
- Master: compressor 3:1 and limiter; measured -16.2 LUFS, -1.6 dBTP;
  decoded MP3 -1.2 dBTP; inside the ceiling.
- Metadata and chapters written; listened on phone, earbuds and car.

## Hand-in check and gate

Hand in: per-track loudness before and after, the master's integrated
loudness, true peak and LRA, the encode settings, the decoded
re-measure, the metadata list. Gate: loudness within 1 LU of the
show's target on every episode; decoded true peak under the ceiling;
each speaker within 2 LU; heard on a phone speaker.

Sources: [S6905][S6907][S6944].

[atmos-binaural-and-downmix]: atmos-binaural-and-downmix.md

[direct-a-voice-take]: ../../playbooks/direct-a-voice-take.md
[radio-and-audio-spot]: ../../playbooks/radio-and-audio-spot.md
[repair-dialogue]: ../../playbooks/repair-dialogue.md
