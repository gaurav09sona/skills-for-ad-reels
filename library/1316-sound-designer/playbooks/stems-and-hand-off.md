# Stems and hand-off

Read when naming, referencing and handing over stems.

**Trigger:** the mix passes and the `sound-pass` is ready.
**Inputs:** the stems, the export, the `sound-pass`.
**Output:** the `stems` rows (by reference) and the Hand-off table.

## Steps

1. Export these stems, each the length of the film, at the film's
   start: `voice`, `music`, `effects`, `bed` (ambience), and the
   `mixdown`. Done when all start at 0 and equal the film's length.
2. Name each by the creative file pattern: client code, creative id,
   `snd`, the stem, language, version (for example
   `rim_c0142_snd_voice_en_v2.wav`). The pattern's home is
   [measurement](../../measurement/SKILL.md).
3. Set formats: WAV 48 kHz 24-bit for stems; the mixdown as the
   destination needs. Peaks at -6 dBFS or lower on stems.
4. Reference each by its place in the store; no file is pasted in the
   document. Record length, level and loudness of each.
5. Write the sound-pass: voice, effects, music, mix, stems, rights,
   what was not checked.
6. Hand to the `film-editor` with the cues, the offsets and anything
   that depends on the picture (a line placed after a title).
7. For a language version: the voice stem changes, the others do not;
   say which stems are common.

## Sign-offs

For a dub, who signs script, voice and final mix is the
[Who signs](dub-an-arabic-film.md#who-signs) table; the creative
director signs voice and mix.

## Decision points

- A stem with a lip-sync need: ask the editor to place it; you give the
  frame.
- A re-cut after hand-off: new version; re-run the grid and the fit.
- A mixdown for broadcast: the specification's file type and the
  automated final read-back.

## Choosing

- Four stems and a mixdown (voice, music, effects, bed): the default;
  fits any film an editor may re-cut or re-language.
- More stems (split effects, split music): only when a dub or a cinema
  deliverable asks for an M&E and a split. Extra stems cost a
  re-measure each.
- Mixdown only: never for a client's editor. It fits a one-off post
  made by the same person.
- Broadcast mixdown: its own file from the stems, per the station's
  sheet.
- A language version: ship the new voice stem and say which stems are
  common; do not re-export the lot.

## Failure modes

- Stems that do not start at 0: the film editor's timeline drifts.
- A stem with the limiter baked in: the editor cannot remix.
- Names that drop the language: the wrong version ships.

**Effort:** 15 minutes.
