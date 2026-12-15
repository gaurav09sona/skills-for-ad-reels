# Playbook: an accessible version of a film, brief to hand-in

Read when a client asks for a film that blind, deaf or hard-of-hearing
viewers can use, or when the agency offers it. It sits under
[mix the piece](../../playbooks/mix-the-piece.md), which owns the mix; this
playbook owns the accessible versions. Verified: 2026-12-14. No claim of
compliance or certification is made anywhere in it. Rules:
[audio description](audio-description.md),
[deaf and hard-of-hearing access](deaf-and-hard-of-hearing-access.md),
[flashes and contrast](photosensitivity-and-contrast.md),
[generated media](accessibility-of-generated-media.md).

## Steps

1. **Take the brief and name the forms.** Which of description, captions
   with cues, a clear-speech mix, a signed version, a transcript. Done when
   each form is listed with the platform that will carry it; a platform that
   cannot carry a second track gets an alternative video.
2. **Check the picture first.** Flash count on the delivered file, contrast
   sample on every title. Done when both are logged; a fail goes back to
   the editor before any description is written.
3. **Find the gaps.** `silencedetect` on the full mix; parse with
   `ad-fit.mjs`. Done when the gap list is attached.
4. **Write the cues.** Per the writing rules; cleared words for any claim.
   Done when each cue has words, a start and a verdict from `ad-fit`.
5. **Fix the extended cues.** Shorten twice, move, then pause or make an
   alternative video. Done when no cue is left as `no gap` or `extended`
   without a decision.
6. **Record and mix.** A distinguishable neutral voice, ducking, same
   loudness as the plain version. Done when loudness and peak match the
   plain file's spec.
7. **Captions with cues.** Speaker names and meaningful sounds; in the
   film's language. Done when a native reader of that language has read it.
8. **Hand in.** Plain film, described version or track, captions file,
   description text file, transcript, the gap list, the checks run and
   what was not. Done when the hand-over lists each file and its check.

## Quality gate

Fail if: a cue lies after its visual; an on-screen price or call to action
is in neither the audio nor the description; the description voice is the
narrator's; loudness differs from the plain version; any flash row is
over three a second or any title is under 4.5:1 without a scrim; a
generated description voice is unlabelled; the hand-over claims a standard
was met. The reviewer's listen outranks every number
([final listen](../../playbooks/final-listen.md)).

## Worked example 1: clinic explainer (invented)

Najm Dental, a made-up Dubai clinic, asks for a 45-second explainer for
its site. Forms: integrated description (the voice-over names what the
animation shows) plus captions and a transcript; a separate track is
rejected because the page player is the client's and cannot switch tracks.
Picture check: no flashes; the white title on a pale teal fails at 3.1:1,
fixed with a darker band. Gaps: none needed, because the script was written
to carry the picture. Result: one file, one captions file, one transcript.

## Worked example 2: product film with no dialogue (invented)

Zahra Oud, a made-up Abu Dhabi perfumer, wants a 20-second silent film of
oud chips and a bottle for a social post. Nothing in it is said, so
integrated description has nothing to carry it; a separate track cannot be
offered on the platform. Chosen: an alternative video with a described
mix, three cues of 5, 6 and 4 words in the film's gaps (music only, so the
gaps are the beat rests); `ad-fit` returns fits for all three at a rate of
2.6 words a second. Rejected alternatives: a long caption over the picture
(hides the product); extended description (the platform cannot pause).
Hand-in: plain film, described film, cue text file.
