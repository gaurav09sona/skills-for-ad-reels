# Audio description: writing, fitting, voicing and mixing for a film

Read when a film, a spot or a page video must be usable by a viewer who
cannot see it, or when a client names accessibility in a brief or a
tender. Not a claim of compliance with any rule. Verified: 2026-12-14.
Tags: [S#] source; [judgment] pack rule; [run here] executed on this host
(FFmpeg 6.1.1, Node 22); [not run].

The agent writes and mixes. A describer and a reviewer who is blind or
low-vision are people; the agent never claims a finished track meets an
accessibility standard. Captions and the wider checklist are in
video-production [accessibility](../../../video-production/accessibility.md);
this file is the description track.
**Trigger:** an accessibility request, or a film whose story is in the
picture (a reveal, a demonstration, on-screen text).
**Inputs:** the locked cut, the dialogue and music stems, the script.
**Output:** a timed description script, a voiced description stem, a mixed
accessible version and a check list.

## What was run, and what was not

- Run here: `silencedetect` on a 10.5 s synthetic dialogue track found two
  gaps (2.5 s and 1.5 s); `scripts/ad-fit.mjs` then checked three cues
  against them: a 4-word cue fits, a 9-word cue and a 5-word cue in the
  short gap need extended description.
- Run here (mix): an invented 20 s programme at -12.1 LUFS with two 3 s
  description lines at -22.2 LUFS, FFmpeg `sidechaincompress` keyed from
  the description, `amix=normalize=0`; results in section 4.
- Not run: a real voice, a real player. The speech rate of 2.6 words a
  second is a [judgment] starting point; time one recorded line and set it.
- Not read: any UAE broadcaster's or regulator's description rule. None
  was found in a primary source, so none is stated.

## 1. What it is, and the three forms

Audio description (also "video description" and "described video") gives
people who are blind or cannot see the video adequately the visual
information needed to understand it, including text shown on screen [S7441].
Forms [S7441]:

- Integrated: the information is written into the main script and spoken
  by the main voice. Cheapest, and best for explainers and training; weak
  for story films, where the picture says what the words do not.
- Separate track or text file: the film is unchanged and a second audio
  track (or a timed text track) carries the description; the player must
  support it [S7441].
- Alternative video: a second version with the description mixed in, in a
  distinguishable voice. The safe form for social platforms that cannot
  switch tracks.

WCAG 2.2 sets it at: 1.2.3 audio description or a media alternative
(Level A); 1.2.5 audio description (Level AA); 1.2.7 extended audio
description (Level AAA), for when the pauses are too short [S7440].
UAE context: the state's term is "people of determination", and federal
and Dubai laws set rights to information (Federal Law No. 29 of 2006;
Dubai Law No. 3 of 2022) [S7445]. The pack names them; it reads no duty
for a brief from them. Whether a client must provide description is the
client's decision with its own adviser, via the `compliance` pack.

## 2. Writing the description

Rules from the guidance [S7441]: describe what is important to understand
the video, not every detail or what the audio already says; describe
objectively, without interpretation or comment; present tense, active
voice, third person; carry all on-screen text (titles, URLs, names,
prices) either in the main audio or the description.
Pack rules [judgment]:

1. Write cues in the picture's order, one idea each, shortest first.
2. Say who, where, what changes: "A woman in an abaya sets two cups on a
   low table" is a cue; "a beautiful moment" is not.
3. Name the product and the call to action once, in plain words.
4. Put the cue at or just before the visual, never after [S7441].
5. Arabic: write the cue in the language of the film, in the same
   register; no machine translation of a description. The Gulf and
   standard Arabic rules are in
   [Gulf and standard Arabic](../../frameworks/gulf-and-standard-arabic.md).
6. Price, offer and claim words are quoted exactly as the cleared copy.
7. Audio description carries what the main track does not: actions,
   characters, scene changes and on-screen text important to the story
   [S6908]. It does not narrate what is already heard. Rank candidate
   gaps by what the picture shows that the sound does not.
8. The Arabic editor signs the Arabic text; a native listener checks it
   ([native-listener test](../../playbooks/native-listener-test.md)).
   Level A (1.2.3) lets a site offer a description or a media
   alternative; Level AA (1.2.5) wants the description [S6908][S6909].

## 3. Fitting to the gaps

Method: find the gaps in the dialogue and music stem with
`silencedetect=noise=-35dB:d=1`, parse with `parseSilence`, then
`adFit(gaps, cues)` returns `fits`, `extended` or `no gap` for each cue
using words, rate, a 0.3 s lead-in and a 0.2 s tail (all [judgment]).
Run here: gaps 3.0 to 5.5 s and 9.0 to 10.5 s; a cue of 4 words at 3.1 s
needs 2.04 s of 2.4 s: fits; 9 words needs 3.96 s: extended; 5 words at
9.1 s needs 2.42 s of 1.4 s: extended.
`extended` means one of: shorten the cue, move it to a bigger gap, pause
the film (WCAG 1.2.7 form [S7440]), or make an alternative video with the
picture held for the cue. Rule: shorten twice before pausing.

Gap finding, option level: `ffmpeg -i x.wav -af
silencedetect=noise=-35dB:d=1.5 -f null -` lists pauses of 1.5 s or more
[S6905]; `d=1` keeps shorter ones for a second pass. List each gap with
in-time, out-time and length. [judgment] A pause with music still counts if
the music is 12 dB under the voice level.
Capacity by hand: (gap seconds - 0.4 s lead-in and tail) x 2.5 words a
second, rounded down: a 4.2 s gap holds 9 words. [judgment] An Arabic line
holds fewer words, so measure the voiced take
([pace and breath](../../frameworks/pace-and-breath.md)).
Extended description pauses the video to fit longer text [S6908]; it needs
a player that pauses, so it is a web option, not a broadcast one.

Trap: silence detected on the dialogue alone misses music and sound
effects that the cue must not bury; detect on the full mix, then decide.

## 4. Voicing and mixing

- A voice distinguishable from the film's voices and neutral in emotion,
  recorded at the same time as or just before the visual [S7441]. A human
  describer, recorded close, no reverb; never reuse the film's own
  voice-over voice. Levels per the dialogue premix.
- Duck the programme under the cue and bring it back after, for every cue
  [S7441]. Rule [judgment]: while a line plays, the programme sits at
  least 10 LU below it, measured inside each line, not on the whole mix.
  Run here, the gap between line and programme residue:
  `threshold=0.02 ratio=8` left the programme at -21.5 LUFS, 0.8 LU under
  the line: fail; `threshold=0.01 ratio=20`, -24.7, 2.5 LU: fail;
  `threshold=0.005 ratio=20`, -30.3, 8.0 LU, an 18 dB duck: close. Outside
  the lines the programme returned to -12.1 LUFS. The fix is to lift the
  description (a voice at the programme's level) and keep a duck of 10 to
  12 dB, attack 20 ms, release 400 ms. The ducking command is in
  [ffmpeg audio mixing and ducking](../../../ffmpeg/audio-mixing-and-ducking.md)
  and loudness in [audio loudness](../../../ffmpeg/audio-loudness.md); the
  described version is delivered at the same loudness as the plain one.
- Speech models, settings and the Gulf voice list:
  [speech models](../../frameworks/speech-models-and-settings.md),
  [Gulf voice shortlist](../../frameworks/gulf-voice-shortlist.md). A
  generated description voice is a synthetic voice: label it as the
  agency labels any generated voice
  ([sound rights and consent](../../frameworks/sound-rights-and-consent.md)).
- Deliver a timed text file too: a WebVTT of the cues is the format the
  guidance shows [S7441], and a transcript that holds the description
  serves viewers who read [S7443].

## Choosing

- Integrated fits: an explainer or a talking-head film; it does not fit
  a silent product film, where nothing is said to carry it.
- A separate track fits: a web page player the agency controls; it does
  not fit a social post, which cannot offer a second track.
- An alternative video fits: social and screens in venues; it doubles the
  files and the review.
- Extended description fits: a dense visual film with short pauses;
  it needs a player that can pause, and it breaks a timed ad slot.
- A transcript with description fits: an audience that reads; it is not a
  replacement for a track where the client claims description.
- A human voice fits a brand film; a generated voice fits an internal or
  draft version, if its consent and licence are clear.
- Describing everything fits no brief: choose what the story needs.
- Do nothing fits: a sound-only piece (a podcast) where there is no
  picture; WCAG's audio-only rows differ [S7440].

Fixes: the cue runs over a line of dialogue, shorten or move it; the
description voice sounds like the narrator, change the voice.

## Worked example, invented

Hatta Honey House, a 60 s web film with no dialogue (music only), at the
Level AA bar the client asked for.

- Gaps: low-level music bars at 0:06, 0:19, 0:33 and 0:47 of 4.2, 3.0, 4.8
  and 3.4 s.
- Capacity: 9, 6, 11 and 7 words. Lines: "A beekeeper lifts a frame of
  honey." (7), "Sunlight crosses the valley." (4), and so on.
- Mix: programme -16.0 LUFS; the line at -16.0; duck 11 dB; gap measured at
  11.2 LU in each line; extended description not used.
- Review: a person who is blind or low-vision listens before publish.

## Hand-in and gate

Hand in: gap table, description script with capacity and word count, the
duck settings, the measured gap per line, the voice and its consent, the
WebVTT, the reviewer's notes.
Gate: every line fits its gap; programme 10 LU or more under the line; no
line narrates what is heard; reviewer sign-off; no claim of compliance.
Sources: [S6905][S6908][S6909][S7440][S7441].
