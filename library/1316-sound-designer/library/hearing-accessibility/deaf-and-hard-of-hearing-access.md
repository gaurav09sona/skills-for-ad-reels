# Access for viewers who cannot hear well: captions, cues, clarity, sign

Read when a film or page must work for viewers who are deaf or hard of
hearing, or in a muted feed. The timed-text conformance rows are in the
quality-reviewer's measured QC; the caption commands are in the ffmpeg
pack; this file owns the sound designer's part. Verified: 2026-12-14.
Tags: [S#] source; [judgment]; [run here]; [not run].

## What was run, and what was not

- Not run: a caption render or a viewer test. The ffmpeg pack shows the
  commands; this file gives the sound designer's rules.
- Not read: any UAE rule on caption standards for advertising. None is
  stated.

## 1. Captions, subtitles, and what goes in them

Captions are a text version of the speech and the non-speech audio needed
to understand the content, in sync with the audio; closed can be hidden,
open cannot be turned off; "subtitles" for the same language is a regional
use, and for another language they usually carry the speech only [S7442].
WCAG 1.2.2 asks for captions on prerecorded media (Level A), and 1.2.4 for
live (Level AA) [S7440].
Arabic and bilingual captions, line breaks and the libass rendering:
[Arabic captions with libass](../../../ffmpeg/arabic-captions-libass.md);
the conformance rows in
[timed text conformance](
../../../quality-reviewer/library/measured-qc/timed-text-conformance.md).

## 2. The sound designer's rules for captions

1. Name the speaker when off screen or unclear; the guidance shows a
   speaker-identified caption file [S7442].
2. Include sound that carries meaning: a phone, a door, a siren, a crowd
   turning, music that sets mood. Skip a sound the picture already shows
   or that does not matter; it is "more art than science" [S7442].
3. Describe music by role, not title, unless a title is the point: [soft
   oud music]. Lyrics in full when they are the message.
4. Write the cue in the language of the film; an Arabic film carries
   Arabic cues, in the register of its dialogue.
5. A sound that is only effect, in a sound-off feed, is not captioned
   unless the story needs it
   ([sound off and silence](../../playbooks/sound-off-and-silence.md)).

## 3. Clarity: a mix that more people can follow

WCAG 1.4.7 (Level AAA) for speech-led audio-only content: no background
sound, background that can be turned off, or background at least 20 dB
below the speech; 20 dB is about four times quieter [S7440]. It is
written for audio-only, but the rule is the best-known measure of clarity
and the pack uses it as a starting point [judgment]: keep music under
speech by 15 to 20 dB in a piece that is mostly speech, and give a plain
voice-only version when the client wants maximum clarity. Method to check
the gap: compare the integrated loudness of the speech stem and the music
stem with `ebur128` ([ffmpeg loudness](../../../ffmpeg/audio-loudness.md));
the levels file is
[levels, ducking and bands](../../frameworks/levels-ducking-and-bands.md).

Trap: a mix made loud for the phone is not clearer; reverb and a high
band of effects mask consonants for everyone with reduced hearing. Check
the speech by listening on a phone speaker at low volume
([phone playback](../../frameworks/phone-playback.md)).

## 4. Sign language

WCAG 1.2.6 asks for sign-language interpretation of prerecorded audio
(Level AAA) [S7440]. The UAE has launched an Emirati sign language
dictionary to standardise the signs used by people with hearing
impairments [S7445]. A signed insert is a production job: a signer on
camera, in a picture-in-picture corner that stays clear of captions and
the logo. The agency does not use generated signing avatars until a
Deaf reviewer has approved the output; the rule is [judgment] and the
reason is accuracy: a wrong sign is an error a hearing reviewer cannot
see.

## 5. Choosing

- Captions only fit: most social films; they do not serve a viewer who
  needs context of sounds unless non-speech cues are in.
- Captions with non-speech cues fit: films where sound carries meaning;
  they cost an extra pass.
- A clear-speech mix fits: a service or public-information film; it does
  not fit a trailer, where impact is the point.
- A signed version fits: a public notice or a service film for a Deaf
  audience, on a client's request; it is a separate shoot and approval.
- A transcript fits: long talks and audio; it does not replace captions
  [S7443].
