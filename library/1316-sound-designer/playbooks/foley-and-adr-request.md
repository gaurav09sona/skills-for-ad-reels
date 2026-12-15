# Foley and ADR request

Verified: 2026-12-10

Read when a film needs a recorded sound the library or generation
cannot give honestly: footsteps, cloth, hands on a product, a
re-recorded line (ADR, automated dialogue replacement). The agent
cannot record. It specifies, requests, and judges what comes back.

**Trigger:** the muted-sound test shows a silence that reads false,
or a line is unusable.
**Inputs:** locked `rough-cut`, the spotting list from
[effects to picture](effects-to-picture.md), the dialogue log.
**Output:** a request sheet for a person, then a check of the
returned files.

## Decide first: library, generate, or record

1. Library or the engine's cue: a join, an interface, a whoosh.
2. Generated effect (`eleven_text_to_sound_v3`): a simple physical
   event, 0.5 to 30 s, checked for music or voice sneaking in. [S6]
3. Recorded foley: when the sound is the story (a pour, a crunch, a
   fabric rub on a hero shot) or a face is on camera and the sound
   must match the lips and hands exactly. Recorded by the performer
   the plan names as a supplier; that is the supplier's job and
   nothing waits for a person's judgment.
4. ADR: a spoken line on camera that is unusable (noise, clipping,
   wrong word, an on-set wind gust). Re-record only if the
   [dialogue repair](repair-dialogue.md) fails.
Done when each missing sound has a source and a reason in the pass.

## The request (to the film's producer or a freelance recordist)

For every item: id, frame range, what the picture shows, the sound
wanted in words, close or wide, dry or roomy, the length, the
format (WAV 48 kHz 24-bit mono), and the file name. For foley add
the surface and the shoe or cloth; for ADR add the line, the
original take's timing, the pace words a minute, the emotion 1 to 5,
the mic distance matching the original, and the room it plays in.
The person records to a picture reference with a 2-pop at 2 seconds
and a slate, 10 seconds of room tone of the same space.

## ADR, Arabic and English

- The `arabic-editor` signs the Arabic line, the number and the name
  before the booth. A voice actor reads the line to picture; mouths
  are graded by frame (A within 3 frames, B within 6; see
  [dub an Arabic film](dub-an-arabic-film.md)).
- Founder or presenter ADR: written consent for the new take, scoped
  to the film. A clone of the voice is not ADR and needs its own
  consent (see [sound rights](../frameworks/sound-rights-and-consent.md)).
- Never ADR a minor's voice without a guardian's written consent and
  the Director's word. [judgment]

## Checking what comes back

1. Count items against the request; names match.
2. Technical: format, length, no clipping above -6 dBFS, noise floor
   10 dB under the quietest line in the film. [judgment]
3. Sync: peak on the frame; ADR within 3 frames; lips checked on
   close-ups by the editor.
4. Room: the added sound matches the room tone of the shot; if not,
   ask the person for a re-record, not a heavy filter.
5. Library check: every library file carries a licence and the
   channel it covers; a free sound site with no licence is not used.
Done when each item passes and the `sound-pass` row names the source
and right.

## Cost

Foley and ADR are a person's paid time. Ask the producer for a quote;
the agent does not book. A short film's foley day and an ADR session
are separate lines in the estimate. [judgment]

## Worked example

Rimal Roastery's 20-second Reel: the pour on shot 3 plays silent.
Generated effect gave a hiss with a hint of music; second try
clean but thin. The request goes to Omar's producer: a 3-second
pour into a ceramic cup, close, dry, WAV 48 kHz 24-bit, with 10
seconds of kitchen room tone. It returns with a 2-pop; peak lands
on frame 450 and passes.

## Choosing

- Library or engine cue: interface sounds, joins and whooshes, free
  and exact. Does not fit anything with a visible hand or foot.
- Generated effect: a single physical event with no lips on camera;
  check for music or voice sneaking in. Does not fit a hero product
  moment, where its texture reads synthetic on earphones.
- Recorded foley: when the sound is the story or the sound must
  track hands and cloth. A half day with a recordist; does not fit a
  budget under the session price, where one clean generated layer
  plus room tone is the honest answer.
- ADR rather than repair: when the line carries a claim, a price or a
  name, or the noise changes with speech.
- Remote ADR from a speaker's phone: only if the pass accepts the
  room; give the room-tone and distance rule, and measure noise.

## Failure modes

- Buying foley for a shot a one-second effect would carry.
- ADR without a slate or room tone, so the voice sits in a new room.
- A recorded sound with a licence left blank.

Guidance for marketers, not legal advice; check the primary source and note the
date read before acting.
