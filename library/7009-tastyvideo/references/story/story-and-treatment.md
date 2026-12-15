# Story and treatment

Write `TREATMENT.md` (start from [../../templates/TREATMENT.md](../../templates/TREATMENT.md)) **before drawing anything**.
The machine-readable side of it (shots, beats, lines, cues, events) goes into a `spec.json` like
[../../templates/spec.json](../../templates/spec.json), which the page, the score, the mixer and the subtitles all read.

## Shape the story

- **One subject, one goal, one turn.** A character (or one object, product or idea) wants something, something
  changes, it ends differently from how it began.
- **Hook in the first 3 seconds.** No slow logo reveal before anything happens.
- **An ending that echoes:** bookend the opening, reveal the scale, or let the character do the thing right the second time.
- **One native move:** a moment only code-drawn animation can do (a line that becomes the next scene, a shape that
  morphs into the logo, a camera that dives into a detail). Put it at the emotional peak.
- **Cut the extras.** One gag the audience reads at thumbnail size beats three they can't.
- **Do not add story beats the user did not ask for** when they gave you a script; serve their words.

Motivational / story shorts: a relatable low moment -> a small decision -> visible effort (montage on an accelerating
grid) -> a quiet payoff + a title card that holds. Explainers: one question -> build the idea in layers (structure
first, then data, then highlight one thing per shot) -> the answer restated visually.

## Make it a show, not a slideshow

- **One big idea with a twist or reveal** that reframes everything before it.
- **An escalating arc** for a prop or character (a meter that climbs every chorus, a pile that grows, a costume
  that upgrades). The audience tracks the escalation.
- **A recurring set that escalates:** the same stage or room returns, bigger or more broken each time.
- **Every narration line gets its own concrete visual gag**, often literal ("burning money": the bills catch fire).
  No line is covered by a generic shot.
- **A palette arc:** each section has its own colours, and the shift marks the turns.
- **A storyboard table per section** in the treatment:

  | time | line | on-screen action | transition out |
  |---|---|---|---|

## The treatment, section by section

1. **Three candidate structures**, a few lines each (single journey, before/after, countdown, a list that turns,
   a loop that breaks...), then the chosen one and why. The first idea is usually the cliché.
2. **Logline and arc:** one sentence, then setup -> turn -> ending.
3. **Benchmark:** learn / don't take.
4. **Shot list:** per shot: framing, angle, camera move, duration (in beats), **main action**, **two small loops**,
   transition in, and **why** it is shot that way.
5. **Beat sheet:** second by second.
6. **Cue map:** tempo, bar grid, instrumentation per section, and on which beat every cut, key action and subtitle lands.
7. **Sound design table:** per section, the ambience bed, the main foley and the music state (incl. the silences).
8. **Subtitle and title design:** font, size, position (inside the safe zone), how they enter and leave.

## From voiceover to shots

When there is narration: split the script into lines, give each line "what the picture shows" (a concrete object,
a metaphor, a character action, a word on screen), a framing and a camera move. Shot durations come from the TTS
word timings (see [sound-voice-music](../sound/sound-voice-music.md)); anchor actions to **words**, not to hard-coded seconds, and convert
to frames at render time. Put transitions and musical accents in the gaps between sentences.

## Design one frame first, then make it live

Before animating a shot, design its single best frame: composition, palette per region, the subject's silhouette.
Then list what moves: the main action (continuous, follows global time when it spans shots) + 2-4 small loops taken
from the scene's own world (steam, blinking light, breathing, drifting dust, a ticking hand). Loops in a loop-able
clip complete a whole number of cycles. Measure motion with `render/qa.mjs` (aim roughly 0.5-8 % moving area per
sample pair; a shot under ~0.5 % reads as a slideshow).
