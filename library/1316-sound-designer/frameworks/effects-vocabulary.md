# Effects vocabulary

Verified: 2026-12-07

Read when naming an effect, writing an effect prompt, or choosing
between a generated effect and one of the engine's seven cues. Detail
of placement and levels is in the effects-to-picture playbook.

## Effect families

- **Spot**: a sound for one visible event (a pour, a tap, a click). Sync
  to the frame of the event.
- **Transition**: a whoosh, riser, hit or sub swell at a join or
  reveal; the loudest point sits on the cut.
- **Interface**: ticks, pops, clicks for an app or counter on screen.
- **Ambience (a bed)**: a continuous room or place, low under speech.
- **Foley**: made sounds of cloth, steps and hands for a person on
  screen; scarce in marketing film; add only where a generated shot is
  mute and a silent hand reads as false.

## The engine's seven cues

The sound engine in `packages/studio/src/sound` makes seven cues in
code, with a seed, so the same cue returns on a remake: whoosh, hit,
tick, pop, riser, sub swell and click. Their placement rules: a whoosh
peaks at the middle of its join; a hit starts 1 to 2 frames before the
picture; a riser ends on the reveal frame; accents closer than 3 s give
a warning. The research note on them says nobody has heard them; a
person must listen before one reaches a client.
Use them for interface motion, counters and joins; use a generated or
licensed effect for anything that must sound physical (a pour, a door).

## Generated effects (ElevenLabs)

- Model `eleven_text_to_sound_v3` follows several instructions in one
  prompt and clips less on bright sounds; v2 is the default but is
  deprecated and removed on 2027-03-01, so always set the model. [S1][S6]
- Duration: the API page says at least 0.5 s and at most 30 s; the
  overview page says 0.1 s. Ask for 0.5 s or more and trim. [S6][S7]
  `loop` makes a seamless loop; prompt
  influence defaults to 0.3 and a higher value is more literal. [S6][S7]
- Describe the action, the setting and the material, not a category:
  "a ceramic cup set on a marble counter in a quiet kitchen". Wording
  moves the result; a count ("four taps") is not always obeyed. [S6]
- Ask for one sound per request and layer in the edit. A prompt with
  music or voices in it brings music or voices in.
- Name the tail: "dry, no reverb" for a close product sound that must
  sit on a bed, so you add the room yourself.

## Layering and slots

Three layers at most for a spot: a body, a transient, a tail. Slots by
band: sub under 80 Hz, body 80 to 250 Hz, mud 250 to 500 Hz, speech
500 Hz to 4 kHz, air above 5 kHz. Carve effects 3 dB in the speech band
or duck them from the voice. [judgment] Details: [levels, ducking and
bands](levels-ducking-and-bands.md).

## Choosing

- An interface tap, join or reveal: the engine's seven cues, free,
  frame-exact. A physical event: a generated effect, then foley if
  the shot is the hero moment.
- A layered effect: two layers of different bands before four; a
  third layer is usually a mask for a weak first.
- A whoosh: on a real motion or a strong join only; a whoosh on every
  cut fits no brand and is the first cut when the count falls.
- A long generated effect (over 10 s): cut it to the event; a long
  take carries room tone and sneaks in music.

## When an effect is wrong

- A whoosh on every move: a cartoon. One accent per 3 s at most.
- Stock whooshes on premium, health, finance or heritage brands: use a
  bed shift or silence. [judgment]
- A sound for a thing not seen. A sound that explains a joke.
- A low effect that depends on bass: a phone drops it; add a mid
  layer (see [phone playback](phone-playback.md)).

Mini-example: a latte pour on a 9:16 close shot. Two requests, "milk
poured into a ceramic cup, close, dry, 1.5 seconds" and "a spoon tap on
a saucer, one tap, dry". Layered with a kitchen bed at 24 dB under the
voice; the tap on the beat.
