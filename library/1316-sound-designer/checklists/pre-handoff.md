# Pre-hand-off check

Run before every hand-over to the `film-editor`. Each item passes or
fails on evidence: a number, a file name or a row. A fail goes back to
the playbook named.

## Rights and sources

- [ ] Every voice, music and effect item has a rights row with holder,
  coverage and proof. (rights framework)
- [ ] No voice clone without written consent on file. No default voice
  of the provider. No trending sound outside a commercial library.
- [ ] For generated music: the plan row, the eligibility row and the use
  (online, broadcast) are written next to the licence line.
- [ ] Every generated item names its model, prompt or plan and seed.

## Voice

- [ ] Every line has a transcript check equal to the script, or the
  difference explained.
- [ ] Every line is within 4 per cent of its slot.
- [ ] Arabic lines carry the `arabic-editor`'s verdict, the register and
  a transliteration.
- [ ] Brand and place names were checked alone.
- [ ] No direction or tag is spoken in a take.

## Effects and music

- [ ] No more than one accent in 3 seconds; the smallest gap is written.
- [ ] Each effect has a frame, a layer and a level.
- [ ] Tempo is measured, with its method and confidence; cuts off the
  beat are listed with their distance in frames.
- [ ] The music ends on a beat or fades 15 to 45 frames; the tail is
  set.

## Mix

- [ ] Target and its source are written (a specification, or an
  assumption said so).
- [ ] Loudness and true peak are measured on the export and sit in the
  target.
- [ ] The voice gap in speech is 12 dB or more.
- [ ] Limiter reduction is 3 dB or less at the loudest peak.
- [ ] Mono fold difference is 3 LU or less.
- [ ] The muted message equals the story sentence.

## Stems and honesty

- [ ] Every stem starts at 0, equals the film's length and peaks at -6
  dBFS or lower (the mixdown at the ceiling).
- [ ] Stem names carry client code, creative id, `snd`, stem, language,
  version.
- [ ] `notHeard` is filled; no line says "heard" or "sounds clean".
- [ ] Open items hold the person's final listen and the Arabic reading.
