# Brand sound system

Read when a brand needs a sonic identity: a sonic logo, a signature
palette of sounds, a voice rule, and rules for how they are used in
every film and audio spot.

**Trigger:** a new brand, a rebrand, a request for "a sound for the
brand", or a run of films whose sound drifts.
**Inputs:** `brand-guidelines`, `creative-direction`, `arabic-brand-sheet`,
existing `sound-pass` documents. Output is a section added to the
brand's `sound-pass` set; the Creative Director signs it.
**Output:** a brand sound sheet: sonic logo spec, voice rule,
palette, tempo and key, loudness profile, what is never done.

## Steps

1. Read the brand's character words from `brand-guidelines` and list
   three sound words for each (warm, dry, bright, round, sharp,
   slow). Done when each character word has a plain sound
   description and one counter-example.
2. Audit the sound already used: count the voices, beds and
   stings across the last five films. Done when the table shows
   what repeats and what drifts.
3. Set the voice rule: gender, age, register (Gulf or standard
   Arabic, the English accent), warmth, pace in words a second, and
   the one thing the voice never does. See
   [cast a brand voice](cast-a-brand-voice.md).
4. Design the sonic logo: 1 to 3 seconds, one to three notes or
   one sound object, ending on a resolved sound; it must work
   in mono, on a phone speaker and at low volume. Make
   five candidates, not one. [judgment] Done when each candidate has
   its prompt, model, settings and seed
   ([speech models](../frameworks/speech-models-and-settings.md)
   for model notes).
5. Test the candidates the way a listener meets them: a phone speaker,
   earphones, a car mono fold, a muted-first film. Pass lines:
   survives the mono fold with 3 LU or less loss; clear at
   -30 LUFS playback; the Arabic brand name said over or before
   it stays understood. Done when a record sheet is filled.
   Results are `to measure in the first real job`; no listener
   panel is run by the pack.
6. Choose and record the rights: music for a sonic logo should be
   made for the brand, with a written assignment from the maker,
   because a logo is used for years and a licence ends. A
   generated logo may not be protectable as one's own; confirm the
   plan's terms ([music and licensing](../frameworks/music-and-licensing.md))
   and take counsel on registration as a sound mark. [unverified]
7. Write the palette: 5 to 8 sounds (the logo, a rising sting, a
   close sting, a UI tick, a bed theme in two lengths, a room
   tone) with a name, a file, a length and a use. Done when a new
   film can be scored only from the sheet.
8. Write the usage rules: where the logo plays (end of film, first
   second of an audio spot, not over speech); its level (voice
   level or 3 dB under); length versions (1 s, 2 s, 3 s); never
   re-pitched, never in a tempo that clashes. Set the loudness
   profile per destination: see
   [levels](../frameworks/levels-ducking-and-bands.md).
9. Check against the cultural frame: no instrument or sound with a
   religious association used as a gimmick; Ramadan variant of the
   bed (slower, sparser); see [UAE angle](../uae.md).
10. Hand the sheet to the Director; keep every file named by
    brand, role and version.

## The mnemonic in numbers

- Length 1.5 to 3 s; 3 to 5 notes; main energy 500 Hz to 4 kHz, so it
  holds in a cabin at about 70 dB and on a phone speaker, which
  carries little below 400 Hz. [judgment]
- Fix tempo and key in the spec. Every version is one phrase cut to
  length: 1 s (the first two notes and the resolve), 3 s (the whole
  phrase), 6 s (the phrase plus a bar of the bed). All three must be
  named from the same notes.
- Test by survival: the 1 s cut must still be named as the brand's.
- Quarter tones (a maqam line) are checked in cents on the export;
  the line is played by a supplier and the generated version stays the
  sketch ([UAE angle](../uae.md)).
- No recitation in the mnemonic; no claim it is registered or
  protectable; counsel decides on a sound mark.
- A spoken tag in two languages: one brand voice in both, or two named
  voices of the same character; the `arabic-editor` reads the Arabic
  name. Record each voice's source, settings and seed.

## Touchpoint table (length, level, the one thing not to do)

- Boarding or entry chime: 1 s version; at speech level; never over a
  spoken announcement.
- App taps and system sounds: under 0.4 s; 12 to 18 dB under speech;
  never the full mnemonic (it would fire hundreds of times a day).
- Cabin or ambient bed: a quiet loop, no melody; 20 to 30 dB under
  speech; never with a vocal; keep the 500 Hz to 4 kHz band free.
- Pre-roll of 6 s: the 3 s phrase first; at the platform's profile;
  never starts with a silence over 0.3 s.
- Film of 30 s: the 3 s phrase at the close, the 1 s at the open;
  never under the speech.
- Hold music: the longest form; 3 to 5 minutes, loop point checked;
  never a loop that clicks, never speech over it that is quieter
  than the music.
- Voice assistant cue: 0.6 to 1 s; one note and the resolve; never
  the same pitch as the app tap.
- Gate or public announcement: the 1 s mnemonic, then speech; the
  shortest form; never a version that masks the first word.
- Each row records its measured loudness; none is "heard" without
  a person: tests of recall, noise, phone and cabin are run by
  people and marked `not run` until then.

## Choosing

- A single film or campaign: skip the system. Pick a voice and a bed
  and record them in the `sound-pass`; a full system for one film
  costs days the brief did not buy.
- A brand with five or more films a year or several channels: the
  full sheet, five logo candidates, touchpoint table. Fits because
  drift is the cost it removes.
- A brand that already has a jingle: audit and codify it; do not
  redesign. Does not fit when the jingle fails the mono and phone
  tests: then propose a short logo beside it, not a replacement.
- Logo from a generated route versus a composer's assignment: use a
  composer with a written assignment when the logo will live for
  years; use a generated one for a campaign tag. A generated logo's
  ownership depends on the plan (see music and licensing).
- Ramadan: a slower, sparser variant of the same bed, not a new bed.

## Decision points

- A tune that is catchy but close to a known song: stop; compare
  with a reference list and ask counsel before use. Close
  resemblance is a rights risk whatever the intent. [judgment]
- A client wants the founder's voice as the brand voice: needs
  written consent and an alternate for when the founder cannot
  record; do not clone silently.
- A small brand with a short budget: skip the full sheet; fix the
  voice rule, one bed and one sting.
- A single film in a one-off campaign: a campaign sound sheet only.

## Quality gate

- Five candidates tested, the record sheet filled, one chosen
  with the reason.
- Every file has its rights line and generation record.
- Usage rules are checkable: a reviewer can open a film and pass
  or fail each rule.

## Failure modes

- The sonic logo is a jingle: too long, never reused. Cap at 3 s.
- Different voices in each film: drift. The audit in step 2 finds it.
- A logo that only works loud: test at low level.
- A logo tuned for English that clashes with an Arabic call.

**Effort:** a full sheet 4 to 6 hours; a light one an hour.
Guidance for marketers, not legal advice; check the primary source and note the
date read before acting.
