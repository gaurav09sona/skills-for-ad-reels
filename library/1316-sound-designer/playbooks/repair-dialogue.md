# Repair dialogue

Verified: 2026-12-10

Read when a spoken recording (founder, presenter, phone shoot) has
clipping, hum, noise or mouth noise. The detailed order and bands
are in the shared video-editing pack (dialogue cleanup); this file
adds the route, the tools and the listen check for this role.

**Trigger:** a recording fails the transcript check or has a
measured fault.
**Inputs:** the original WAV, the script, the transcript, the
`sound-pass`.
**Output:** a repaired file, a before and after, and a listen list.

## Order of repair (always this order)

1. Keep the original untouched; work on a copy.
2. Clipping: de-clip first, before any noise tool. A clip that
   is flat for more than a few samples is gone: ask for a re-take.
3. Hum: notch at the mains (50 Hz in the UAE) and its harmonics
   (100, 150 Hz); cut no more than 12 dB. [judgment]
4. Broadband noise: reduce by 6 to 12 dB; a cut over 12 dB makes the
   voice watery. Judge by the signal-to-noise ratio and the transcript.
5. Mouth noise: de-click, de-ess, breath trim, last.
6. Re-measure: signal-to-noise, then speech-to-text against the
   script. Done when every word is recovered and the voice does not
   sound processed to the read-back and the reader panel.

## Tools and how the agent gets them

- iZotope RX: de-click, de-clip, de-hum, spectral repair and a
  dialogue isolate; the maker's page lists them. [S29] The client's own
  user runs it; the agent writes the settings spec.
- DaVinci Resolve Fairlight: noise reduction, de-hum, de-esser on
  the picture-locked timeline. [S30]
- Adobe Audition and Pro Tools: also repair; their pages could not be
  read (blocked) so no control is named here. [unverified]
- ElevenLabs voice isolator: strips background noise from audio or
  video; costs 1,000 characters per minute; up to 500 MB and one
  hour; formats include WAV, MP3, MP4, MOV. [S22] It is not
  optimised for music vocals. The repository's adapter does not call
  it yet (a shared-pack gap), so the client's own user runs it in the app, or a
  signed generation plan line is added by the generation
  specialist. This role never pays itself.
- FFmpeg-class filters: notch and high-pass, for the agent's own
  measured pass.

## Read-back check (automated, from the not-heard list)

Run `packages/audio-check` and `packages/captions` read-back on the
repaired file: the word before and after each cut, breath at line
starts, sibilance and the room tone under silences are read from
words, timings and spectra. Reader panel on the transcript. Write
each answer on the [final listen](final-listen.md) list; a quality a
machine cannot read stays `not checked`.

## A late or absent speaker's recording

- A recording of a person who has died (a voicemail) is repaired and
  used only as it is: no new words, no clone, no stretch. Consent
  comes from the heirs; see
  [sound rights](../frameworks/sound-rights-and-consent.md).
- Clip at a word (say 0:21): de-clip first; if the word cannot be
  recovered, keep it as heard, never rebuild it.
- Order stays: de-clip, then hum or wind, then broadband, with a cap
  of 12 dB on noise cut; the work is a supplier's or the client's own
  user's job and nothing waits for a person's judgment; the original
  is kept untouched.
- If the file was uploaded to a free site "to test", follow the
  leaked-upload steps in the rights file: the uploader deletes the
  file and the account, the family is told, no test output is used.
- If the heirs do not agree, the file is not used: plan the
  film without it.

## When to stop

If the cure needs more than 12 dB of noise cut, or the transcript still
misses a word, stop and ask for a re-record or [ADR](foley-and-adr-request.md).
Do not make a clone of the speaker to hide a bad take (consent).

## Worked example

Tharwa Advisory: Hessa's phone take has fan hum at 50 Hz and a
clipped word at 0:14. De-clip fixes the word; notch 50 and 100 Hz at
9 dB; broadband reduced 8 dB; transcript matches 100 per cent. The
phone-speaker read-back goes to the `quality-reviewer`.

## Choosing

- Clipped for more than a few samples in a row: ask for a re-take
  or ADR. De-clipping fits only brief, isolated peaks; it does not
  fit a flat-topped phrase, which the tool can only guess at.
- Steady hum or air-conditioning: notch or broadband reduction, 6 to
  12 dB. Does not fit when the noise changes with speech; use a
  spectral tool by hand or re-record.
- Phone or lav recording with room echo: reduce and isolate once,
  then judge by transcript. A voice isolator fits noise, not reverb;
  heavy dereverb makes the voice watery, so re-record if the words
  survive only by a hair.
- The speaker is a founder who cannot re-record: repair as far as the
  transcript passes and stop (see "When to stop"); do not chase a
  studio sound.
- A brief with budget for a booth: ADR beats repair for a spoken
  claim, a price or a name; repair is for atmosphere and rough takes.

## Failure modes

- Noise reduction before de-clip.
- Cutting over 12 dB so the voice goes watery.
- Calling it fixed without a transcript check.

Guidance for marketers, not legal advice; check the primary source and note the
date read before acting.
