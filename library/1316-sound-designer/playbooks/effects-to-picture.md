# Effects to picture

Read when spotting, choosing and placing effects on a locked cut.

**Trigger:** a locked `rough-cut` with joins, product shots and any
interface on screen.
**Inputs:** `rough-cut` (`shots`, `rhythm`, `timelineRef`),
`generation-plan` (effects assets), `brand-guidelines`.
**Output:** the `effects` rows of the `sound-pass`: id, event, frame,
source, layer, level, right.

## Steps

1. Spot the film with the sound off: list each visible event worth a
   sound (a pour, a tap, a reveal, a join, a number counting). Done when
   the list has frames and no more than one accent per 3 seconds.
   ([vocabulary](../frameworks/effects-vocabulary.md))
2. Choose the source per event: the engine's cue (interface, joins) or
   a generated or licensed effect (anything physical). Done when each
   row names its source and model.
3. Set the brand's weight: premium, medical, financial or heritage
   brands get few or no whooshes; a young food or app brand more. Done
   when the brand's weight is a line in the pass.
4. Place each effect on the sync point, by the method in "Sync on a
   blurred frame" below. A riser ends on the reveal; a whoosh peaks at
   the middle of the join.
   ([sync](../frameworks/beat-grid-and-sync.md))
5. Set levels against the voice: accents 6 to 10 dB below; beds 20 to
   30 dB below. High-pass 150 to 300 Hz on an effect near speech.
   ([levels](../frameworks/levels-ducking-and-bands.md))
6. Add a bed for each place: one room tone per location; crossfade 6 to
   24 frames at a cut; never digital silence under a cut.
7. Remove: mute all effects, add back only the ones the film misses.
   Done when the count has fallen; keep that count.

## Sync on a blurred frame

Read when picture is blurred (a door in motion, a pour, a hit on a
reveal) and the contact frame is not obvious.

1. Step through the event frame by frame. The sync point is the first
   frame of visible contact (the first frame the change can be seen),
   never the last blurred frame. Done when the frame number is written.
2. Place the peak on that frame. The onset may lead by 1 to 2 frames
   so that the peak lands on it. Done when the cue row holds the peak
   frame and the onset frame.
3. Know the asymmetry: sound early is noticed at a shorter offset than
   sound late. The broadcast detectability thresholds are about 45 ms
   with sound early and 125 ms with sound late; the recommended zone
   is narrower, +25 ms to -100 ms [S38]. Run
   `node scripts/sync-window.mjs <fps>` for the film's rate and write
   both limits in frames on the cue row. Done when the window is on
   the row.
4. Aim for the contact frame. The late allowance is a tolerance, not a
   target; never place a peak late on purpose. Done when no peak sits
   later than the contact frame without a written reason.

Worked example (invented), with motion blur: a Dubai furniture film
at 25 fps, a wardrobe door swings shut. Frames 118 to 121 show the door blurred;
the edge first meets the frame at 122 and the gap is closed in 122.
Last blurred frame is 121: wrong. First frame of visible contact is
122. `sync-window.mjs 25` prints: 1 frame 40 ms; sound early limit 1.1
frames; sound late limit 3.1 frames. Cue row: fx-07 door close,
contact 122, onset 121 (1 frame before), peak 122, window 1.1 early
to 3.1 late, aim 122.

## Choosing

- Spotting by ear first, then by picture: do not. Spot the muted
  film; sound first adds effects the picture does not need.
- Premium, medical, financial or heritage brand: few or no whooshes,
  one real sound per product moment. A young food or app brand: more
  accents, still 3 s apart. The weight is the brand's, not the
  editor's taste.
- A physical event (pour, tap, door): a generated or recorded
  effect with a sync frame. An interface or a join: the engine's cue.
  A recorded Foley layer only when generated hands or steps read
  false; it costs a session.
- A weak join: tell the editor. A whoosh over a weak join fits no
  brief; it hides the fault and the client hears it.
- A phone-first piece: lower sharp attacks 2 dB and keep body in the
  mids; a bass-led effect does not fit a phone speaker.

## Decision points

- An effect that depends on bass: add a mid layer or drop it.
- A generated shot has silent hands or steps: add one Foley layer only
  if the silence reads false on the muted-sound test; a recorded one
  goes through the [foley and ADR request](foley-and-adr-request.md).
- A cue with a sharp attack on a phone speaker: lower 2 dB, soften with
  a 1 to 2 ms fade. [judgment]
- A join that needs a whoosh to work: tell the editor the join is weak.

## Failure modes

- A sound on every cut: more than one transition sound per 10 s.
- The same hit twice in one piece.
- An effect louder than speech anywhere.
- A sound that does not match the picture (a metal whoosh on a soft
  fade).

**Effort:** 30 to 60 minutes for a 30 s film.

## Hand-in check

Ask before sending:

- Is each effect's sync frame the first frame of visible contact, with
  the window from the script on its row?
- Is any accent closer than 3 seconds to another, or louder than
  speech?
- Does each sound have a source and a right on its row?
- Is the revision the client may ask for the one free round, on the
  agency, with no line for it on the quote; is a new direction a
  change order at cost sheet x 5, paid first (ledger 4gg, 4ea)?
- Does the first preview leave at least five days before the due date,
  with 48 hours for the client and silence taken as approval (4ft)?
