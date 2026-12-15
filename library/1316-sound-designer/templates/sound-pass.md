# Template: sound-pass

One per locked film: the voice, effects, music and mix of one version,
with its stems by reference. It stays inside the agency and has no
signer: the `film-editor` takes it into the `video-deliverable`. Fill
every field. Where something does not apply write "Not applicable:" and
why; where it is not yet known write "Not known:" and how it will be
found. Nothing is described as heard: a field about listening says
"measured" or "not checked". Playbook:
[make the sound-pass](../playbooks/make-the-sound-pass.md). Examples
follow this block heading for heading.

```
# Sound pass (`sound-pass`)

- Client: client name
- Version: v<n>, YYYY-MM-DD
- Author: `sound-designer`
- Status: draft | superseded
- Built from: `rough-cut` v<n> (required, signed off);
  `generation-plan` v<n> (required, signed off, voice, effects and
  music assets accepted); `creative-brief` v<n> (required);
  `brand-guidelines` v<n> (required); `arabic-brand-sheet` v<n>
  (required when a voice speaks Arabic, signed off)

## Voice
Rows, one per spoken line: id; line (the script line id and its
words; for Arabic the text, a transliteration and a gloss); language
and register (standard, white dialect, Gulf: quoted from the brand
sheet); voice (id and how it was made: library, designed, cloned with
consent); model; settings as pairs (stability, similarity, style,
speed); seed; asset (the generation-plan asset id of the accepted
take); start and end in frames and seconds; the transcript check
(equal to the script, or the difference and its cure); right (the
rights row: holder, covers, proof). For Arabic add the
`arabic-editor`'s verdict and its date.

## Effects
Rows, one per sound: id; event (what is seen); frame (the event's
frame at the film's frame rate); source (engine cue, generated, or
licensed); the model and prompt, or the cue and seed; layer (body,
transient, tail, bed); level in dB against the voice; asset; right.
State the count of accents and the smallest gap between two in
seconds. Beds: one row per place, with its crossfade in frames.

## Music
The track: asset; source (client file, library, generated); model and
prompt or plan, or the licence line; tempo in bpm measured, its method
and its confidence; first beat frame; the cuts on a beat and the cuts
off it with their distance in frames; start frame; tail; level in dB;
right (plan row and use when generated, or licence line). When there is
no music write "Not applicable:" and the reason.

## Mix
Fields: frame rate; length in seconds; platform and placement; the
target (integrated loudness, true peak) and where it came from (the
destination's specification, or an assumption said so); measured
integrated loudness, short-term maximum and true peak of the export;
voice gap over music in speech in dB; duck depth and method; limiter
reduction in dB; mono fold difference in LU; the transcript check of
the whole mix; the muted check (the message from text and frames); and
`notHeard`: the list of what the read-back cannot reach.

## Stems
Rows, one per stem: stem (voice, music, effects, bed, mixdown);
reference (the store place or file name); length in seconds;
peak in dBFS; loudness; common to all language versions (yes or no).

## Open items
| Item | Owner | Due |
|------|-------|-----|
Risks, unverified items and decisions still open, one row each; owner
is an agent id, `client` or a named person with their role; due is
YYYY-MM-DD or a dash. Held as `not checked`: the phone and earphone
listen, any low effect or swell. The Arabic reading is the reader panel.

## Hand-off
| To | What they do next | By |
|----|-------------------|----|
One row per consumer: `film-editor` (places the stems into the
`video-deliverable`), `quality-reviewer` (reads back the finished
film); give the stem references; by is YYYY-MM-DD or a dash.
```
