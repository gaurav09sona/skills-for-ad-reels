# Music for the piece

Read when choosing, making or licensing the music of a film.

**Trigger:** a locked cut with a music slot, or a client track offered.
For a new social client the prompt is written earlier, before the
quote (prompts-before-quote.md); the audition and
the fit here run after the client accepts.
**Inputs:** `rough-cut` (`rhythm`, `structure`, `lengthSeconds`),
`generation-plan` (music asset), `creative-brief`, `brand-guidelines`.
**Output:** the `music` row of the `sound-pass` with source, tempo,
length, right and the fit decisions.

## Steps

1. State the music's job in one line: lift the hook, carry mood under a
   voice, drive a montage, or none. Done when the line is written. If
   the job is none, say so and design a bed instead.
2. Set the brief: mood words, instruments, tempo, energy shape (a
   short build, a drop, an end), length plus a 1 to 1.5 s tail,
   instrumental. Done when it fits in a prompt of under 4,100 characters
   or a composition plan. ([music](../frameworks/music-and-licensing.md))
3. Choose the route: client track, library, generated. Done when the
   route's right is recorded (plan row and use: online, broadcast).
4. Audition three: place each under the voice on the hardest 6 seconds
   of the film. Reject any whose mids bury the voice at a 12 dB gap.
   Done when one stays.
5. Measure the tempo and first beat; write them. Done when the grid
   is in the pass. ([grid](work-to-the-beat-grid.md))
6. Fit the length: a plan with section durations, or a track of the
   right length; fade 15 to 45 frames; the end on a beat.
7. Check likeness to a known piece by the prompt and a reader-panel
   check of the title and lyrics against known pieces.
   Done when no known tune is named.

## Decision points

- The client supplies a track: the licence line first, then the fit.
  A track with no licence is not used, whatever the client says.
- A generated track for broadcast, TV, radio or in-store: stop and
  ask; most plans exclude them. [S10]
- Vocals: only with a strong reason; check the words and the rights.
- The track has a strong theme at 0:08 and the voice starts at 0:03:
  choose another or start the theme later by editing a bar.
- Music-led film with no voice: lead the mix with the track; pace it
  for the picture, not the reverse.

## Choosing

- A voice-led spot: a sparse bed, mids kept clear; audition on the
  hardest six seconds. A dense, bright track fits a montage, not a
  voice.
- A music-led film with no voice: the track leads; choose for shape
  (a build and a clean end), then cut to the grid.
- A tight fixed length: a generated track with a composition plan, so
  section lengths hold. A library track fits only with cut-downs or
  stems, else the edit shows.
- A client track: licence first, fit second; a track with a theme
  that lands on the voice's start loses to another or an edited bar.
- Vocals: only with a reason and a rights check; instrumental is the
  default under speech.

## Quality gate

One music item, one rights row, tempo measured, tail set, voice gap
at least 12 dB in speech.

## Failure modes

- Music chosen alone, then the voice lost under it.
- A track that peaks twice in a short film.
- The prompt's tempo taken as the measured tempo.
- An instrumental that quietly has a choir.
- Lyria music taken as a master: it arrives as 44.1 kHz source. Measure
  loudness and true peak before mastering (gemini music-guide.md).

**Effort:** 30 to 90 minutes plus remakes.
