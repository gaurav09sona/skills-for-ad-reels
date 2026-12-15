# Chant, singing and sung hooks

Verified: 2026-12-13

Read when a film or spot has a sung line, a vocal hook, a group
chant (a crowd, a team, a family) or a request for "a nasheed-style"
voice. This is voice work: casting, writing for the voice, direction,
the pitch check and the rights. Maqam as a tuning is in
[UAE angle](../../uae.md); recitation of scripture is never a bed or a
mnemonic (same file, and
the creative director's Ramadan sound framework).
The agent specifies, checks and edits; a singer and a producer are
people, and nothing is bought here.

**Trigger:** a brief says sing, hum, chant, vocal hook or nasheed.
**Inputs:** the brief, the signed Arabic or English text, the music key
and tempo, the destination.
**Output:** a vocal brief, a check of returned takes, and a rights
line.

## What a top practitioner holds

- A line that is sung must be written for singing: vowels carry the
  note, so stress words land on long vowels and the consonant clusters
  are thinned. A spoken line forced onto a melody sounds bad.
- Range before taste. Give the singer a key that sits in the middle of
  the range, with the tune's highest note inside the chest voice for a
  male voice (about D3 to D4 for a baritone) and within the head voice
  for a lighter one. [judgment] Transpose the track, not the singer.
- A generated voice sings only to the limits of the music model in use;
  quarter-tone phrasing, ornaments and Arabic vowel quality are not
  controls it offers ([UAE angle](../../uae.md); see
  [music craft](../../../elevenlabs/music-craft.md)). A person sings a hero
  hook; a generated vocal is a sketch.
- A group chant is a texture of timing, not volume. Eight to twelve
  stacked takes of one voice, each moved by a few milliseconds, sound
  like a small crowd; the crowd is built from timing and spread, not from
  gain. [judgment]
- Sacred recitation is not a hook (see the linked files). A tune in
  the style of a nasheed is a musical genre: it still needs a
  composer, a lyric and a performer with a clear licence
  (the film producer's clear-a-track playbook).

## Method 1: write the line for the voice

1. Count the syllables per beat. A tagline chant fits 4 to 8 syllables
   per bar at 90 to 110 BPM. [judgment]
2. Put the stress on the beat, the brand word on a long note.
3. Replace clusters (many consonants together) with open vowels where
   the meaning allows; the Arabic editor signs the change.
4. Read it aloud to a metronome before it is sent.

## Method 2: measure the pitch of a returned take

Rule: a sung take is checked for pitch against the key and the maqam
steps before the edit.

1. Track pitch with librosa `pyin` (frame length 4,096, `fmin` and `fmax`
   set to the voice range), take the median per note.
2. Convert to cents against the tonic: 1,200 x log2(f / f0).
3. Compare with the intended steps. Run here: four pure tones at 0,
   150, 300 and 500 cents (the steps of a bayati jins) read 5, 155,
   305 and 505 cents. The tracker added a constant +5 cents, so
   deduct a measured offset before judging, and treat a voice within
   plus or minus 15 cents of a step as in tune; that is the spread
   between players and regions ([UAE angle](../../uae.md)). [judgment]
4. A half-flat note that lands near 100 cents (the equal-tempered
   note) means the singer or the generator is on a piano pitch. Ask for a
   re-take with the reference tone.

## Method 3: build a group chant

1. Record one voice 8 to 12 times with a click and no reverb.
2. Align the takes to the click, then offset each by 5 to 30 ms
   within a spread, panned across a stereo width of 60%. [judgment]
3. Add a second layer an octave up for a lighter voice and a call from a
   lead voice for call-and-response.
4. Keep the loudness of the sum under the lead: the crowd is 6 to 8 dB
   below the lead. [judgment]

## Choosing

- A person sings when the line is the brand; a generated vocal fits a
  sketch or a texture with no quarter-tone ornament.
- A hum or a vowel pad fits a film that needs the human voice without
  words; a chant fits a team or crowd brief; a song with a lyric
  fits only a client who owns or licenses the words and the music.
- Stacked takes fit a crowd built by one performer; a real group in a
  room fits a hero moment with a wide space.
- Never choose recitation for any of these ([UAE angle](../../uae.md)).

## Worked example, invented

Souq Marina Sports (fictional), a 20 s film with a fan chant for a
national football week. The chant is "يلا يلا سوق مارينا" ("Yalla, yalla,
Souq Marina": come on, come on) at 100 BPM. The compliance
pack bars the flag and the emblem in paid ads
([compliance](../../../compliance/national-symbols-and-sacred-text.md)),
so the chant carries no flag shout and no emblem in the picture.

- Syllables: 6 per bar, stress on "Souq" on beat 1.
- Ten takes from one singer, offsets 5 to 30 ms, 60% width, crowd
  7 dB under the lead; pitch check shows the chant within 15 cents of
  the tonic after a +5 cent tracker deduction.
- Rights line: lyric written by the client, composition by the
  agency's composer under a written work-for-hire; singer's release on
  file.

## Hand-in check and gate

Hand in: the vocal brief (key, tempo, range, text signed), the pitch
table, the crowd settings, the rights line. Gate: pitch within 15
cents of the intended steps after the offset; text signed by the Arabic
editor; no recitation anywhere; rights line filled.

Sources: [S6927]. Guidance for sound craft only; it makes no claim of
rights clearance.
