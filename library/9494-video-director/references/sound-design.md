# Sound design (read at the start of every sound phase)

Library: your own SFX folder (for example the Sonniss GDC bundle plus your recordings). Cut cues with
`python tools/sfxlib.py sfxmap.json --lib "<your SFX folder>"`. A new sound family per film.

The user sent three videos on 2026-12-02 and said: "this is what good sound design is, I want you to
apply it when you're in the sound phase." What follows is what they teach, turned into how this engine
does it. Sources:

- Skymography, "How To Sound Design ANYTHING." (26 min) — youtube.com/watch?v=c0YINYT4Ozw
- Jacob Nordin, "Sound Design for Cinematic Filmmaking | My Process" (10 min) — youtube.com/watch?v=I66_LmOTlSk
- Herman Huang, "3 Sound Design Secrets That Feel Like CHEATING" (7 min) — youtube.com/watch?v=tzfzkTAQsnE

## 1. Priority first: the attention box

The viewer has a fixed amount of attention; picture and sound share it. Before choosing any sound,
rank the three elements for THIS film (Skymography):

1. **Voice** is primary in every explainer. Nothing may make a word harder to hear.
2. **Music** is secondary: it carries momentum and tone. (Films here have had none; offer a bed.)
3. **Sound effects accent.** Their job is to lift the picture and the voice, never to pull the viewer
   away from the point.

"Sounds mixed too loud" is the mistake all three name. When in doubt, quieter.

## 2. Build in this order (Nordin's process)

1. **Voice**, then **music** if there is any.
2. **Ambience** for every world: the background that says where we are (wind, room hum, water, birds).
   Present, never noticed.
3. **Environmental sounds / foley:** everything on screen that would make a sound (a step, a ball
   bounce, a glass set down). They do not draw attention; they make the world solid.
4. **Creative sounds:** whooshes on cuts, camera moves and transitions so they feel intended; risers
   into a reveal or a change of energy; impacts on the hit; clicks on text and fast cuts.
5. **Mix** (section 7).

## 3. Layer by frequency, do not hunt for one perfect sound

A single whoosh is fine for a small move. A big moment needs layers that sit in different parts of the
spectrum (Huang's "layer cake", Skymography's lows / mids / highs):

- low: a bass drop, a sub hit, a deep whoosh
- mid: the body of the sound (the whoosh, the impact, the cloth)
- high: clicks, air, a shimmer, a metallic tick

"Layering is a way to get sounds that don't exist yet": two winds make one new wind; a rain-jacket
rustle plus a metal hit plus a bass drop is a suitcase landing. In `film.js` a layered moment is two or
three `fx()` calls on the same frame with different cues and gains.

Choose which bands to fill as a decision about feeling: heavy lows make a world feel heavy or intense;
high clicks make it tactile. Keep one band for later: if the opening lives in mids and highs, the lows
arriving in the second half are the contrast.

## 4. Shape the sound you have (`tools/sfxlib.py` per-cue options)

| Technique from the videos | In `sfxmap.json` |
|---|---|
| Muffle a sound so it sits under voice or music ("take out the high end") | `"lowpass": 2500` |
| Thin a sound, phone-speaker or far-away feel | `"highpass": 800` |
| Slow it down without pitch correction: longer and deeper | `"pitch": -3` |
| Speed it up: a click that takes less time | `"pitch": 7` |
| The same sound, slightly different each time (fast cuts, repeated steps) | several cues with `"pitch": -1, 0, 1` and different `start` |
| Ascending clicks as a riser ("each one pitched up one step") | cues with `"pitch": -4, -3, -2 ...` |
| A reversed impact is a riser that ends on its peak | `"reverse": true` |
| Push a sound into the distance, or give a dry hit a tail | `"reverb": 0.4` |
| Place it left or right, follow something across frame | `"pan": -0.5` |

## 5. Sound may be non-literal

"Your viewer isn't seeing a layer stack; they're experiencing a stream." Pick by the feeling, not by
the label on the file: a heavy rain jacket for luggage, clock ticks or bike gears for text clicks,
cracking ice for something breaking. Huang's version (emotional realism): limit a film to one family
of sounds (only nature, only mechanical) and mismatch on purpose.

**Commit to one style per film.** Gritty bass hits do not belong in a calm explainer; clean bells do
not belong in a streetwear promo. Write the film's sound family in the beat sheet (for a body-science account:
soft, organic, wet/wooden, calm) and take every sound from it.

## 6. Tension, release, silence

- **Riser → hit → whoosh:** build into a change, cut the riser off on the last frame, release with the
  impact or the whoosh. A riser can be a reversed impact or ascending clicks.
- **Anticipation on transitions:** the whoosh starts as the camera starts to accelerate and peaks on
  the swap, which is what `peak` in sfxmap is for.
- **J-cut / L-cut:** let the next world's ambience fade in ~0.3–0.5 s BEFORE the cut and let the old
  one ring out after it. That hides the seam. Start a bed cue at `C[i] - 0.4`, and give beds a `fade`.
- **Tie shots together** by letting one sound's tail run across several cuts.
- **Silence is a tool.** A quieter moment, or everything dropping out for a beat before the payoff,
  makes the return hit harder. Do not fill every second.
- **Per-cut micro sounds:** on a fast montage, each shot gets a few frames of its own sound (water,
  bike, train). Together they read as the place.

## 7. Mix

- Every cue is tried, listened to in context, and lowered. A sound that distracts from the voice or
  music is removed, even if it is "correct" ("it was worth a try").
- Carve room instead of only turning down: low-pass effects that fight the voice's clarity; keep
  ambience below the voice band's level.
- Sync by ear to the frame of the action; if a cut is a frame off the beat, move the sound to where it
  FEELS consistent.
- Nothing clips: render through `loudnorm` with a true-peak ceiling (TP −1.5), and check the summary.
- Listen on phone speakers as well as headphones before delivery: lows vanish on a phone.

## 8. Music in and out (Huang)

- Into a song with no lead-in: reverse its first beat (or its tail) and use that as the riser.
- Out of a song: cut before the next beat and let a reverb tail ring over the end.
- Layer a riser / swell / suck-back under either one, and an impact on the last hit if the ending
  should land hard.

## 9. Checklist before showing a film

- [ ] Sound family named; every cue belongs to it.
- [ ] Every world has an ambience bed, entered with a J-cut and left with an L-cut.
- [ ] Everything on screen that would make a sound has one, on the frame, quiet.
- [ ] Big moments are layered across low / mid / high; small ones have a single sound.
- [ ] Each transition has a whoosh that peaks on the swap; the two or three biggest have a riser before.
- [ ] Text and captions that pop get a soft click or tick, pitched so repeats differ.
- [ ] At least one place where the sound drops away before a payoff.
- [ ] The voice is clear over every cue; anything competing was low-passed, lowered or cut.
- [ ] No clipping; loudness and true peak checked.
- [ ] Listened to the whole film with sound, start to finish, before sending it.
