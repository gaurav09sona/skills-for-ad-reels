# Cinema trailer sound

Verified: 2026-12-11

Read when a trailer, teaser or brand film will play in a cinema. The
numbers and palette are in
[trailer and theatrical sound](../frameworks/trailer-and-theatrical-sound.md).
Cinema numbers are for this job only; an online cut follows its
network's profile in `packages/delivery-profiles`.

**Trigger:** a locked trailer cut with a cinema booking.
**Inputs:** the signed `rough-cut` with its frame list, frame rate and
tempo; the `generation-plan` (effect, music and voice requests); the
distributor's delivery sheet; the stage booking and its calibration
sheet; the screen list (5.1 or Atmos).
**Output:** the `sound-pass` for the trailer: a cue sheet by frame, the
sound arc by act, the masters and stems, a run sheet, a list of what is
declined, held or handed to a person, and the `not checked` list.

## Steps

1. Count the cut. Write frames, frame rate and tempo; one beat is
   fps x 60 / bpm frames (24 x 60 / 90 = 16). Mark which cuts land
   on the grid and which lead (title, speech, impact). Done when
   every act has its first and last frame and its grid.
2. Read the clips. List each generated clip that carries its own
   sound; mute it at ingest; write the shot, frames, and "phrase
   never used". Done when no baked sound is in the stems.
3. Rule the wishes. A late person's voice cloned, a copied drop, one
   loud file for all rooms are each declined with the reason and an
   offer (cast voice; original design; two masters).
4. Write the cue sheet: frame in, frame out, layer, source, level
   against speech, and for every hit the offset in frames. Hits start
   1 to 2 frames early, risers end on the cut, whooshes peak mid-join.
5. Write the dropout in frames (12 to 24) and the silences used
   (at most two). Done when no riser crosses a dropout.
6. Budget the requests: effects at most as many as the plan holds, each
   30 s or less; music requests within the plan; voice requests
   none unless a plan line is added by the generation specialist.
   Record model, settings and seed for each.
7. Send the day: write the stage request and the run sheet (below);
   the mix is made at the stage by the stage's engineer, a supplier's job;
   nothing waits for a person's judgment. The room is calibrated.
   The agent never reports a room it did not hear.
8. Set the ceiling: the distributor's Leq(m) figure, written "confirm
   with distributor", measured on the 5.1 print master by the stage;
   any excess is cured by lowering the whole master.
9. Make the online masters from the signed mix after the stage day:
   16:9 and 9:16, each to its network profile; measured on the export.
10. Route faults: a mouth that leads the voice goes to the
    `film-editor`; Arabic line and subtitle to the `arabic-editor`;
    rights doubts to the Director. Hand the stems and the list.

## Run sheet for an 8-hour stage day

- 0:00 to 0:30 line up, check the room's calibration sheet, sync to
  the first frame and the 2-pop.
- 0:30 to 2:00 premix: dialogue and any voice, with the Arabic line
  against its subtitle.
- 2:00 to 3:30 effects: hits, risers, whooshes to the frame offsets;
  the dropout and the silences.
- 3:30 to 5:00 music: the pulse, the cuts on 16-frame multiples, the
  designed low tone.
- 5:00 to 6:30 final: the three acts played through; density of
  Act III checked against the ceiling.
- 6:30 to 7:15 stem print: D, M, E, 5.1 print master, Atmos bed
  and objects.
- 7:15 to 8:00 checks: Leq(m), sync at the first and last frame,
  the mono and stereo fold of the 5.1, and the online fits begun.
- A slip of an hour is taken from the checks, never from the final.

## Decision points

- The distributor gives no ceiling: write "not confirmed" and mix
  to the cap the stage names; never invent one.
- A picture change would save the sound: ask the `film-editor`
  first; do not bend the music to a cut that is off the grid.
- The booking is only 5.1: deliver 5.1; offer Atmos when the
  booking allows; state the cost of a second day.
- The client wants the room number online: decline, offer the
  second master.

## Choosing

- Cinema booked, distributor sheet in hand: mix to its Leq(m) in the
  calibrated room at the stage. A LUFS target does not fit a room.
- No sheet: write "not confirmed", use the stage's cap and the 82 dB
  Leq(m) figure on file as an assumption, labelled. Never state a
  cap from memory.
- Online and cinema from one mix: no. The online master is made
  after the stage day, to the network profile; the room mix played
  online is quiet and wide, and the phone mix in a room is thin.
- 5.1 booked: deliver 5.1; offer Atmos only if the booking allows it
  and the cost of a second day is written.
- A clip with its own sound: mute at ingest, whatever its quality; a
  generated phrase carries a rights risk the stems must not hold.

## Failure modes

- Reading a LUFS meter in the cinema job.
- A trailer whose Act III has the same density as Act I's stings.
- Two voices in the same line (generated and cast).
- A print master with no stems: the distributor cannot re-cut it.

**Effort:** the planning 2 to 3 hours; the stage day 8 hours.
Guidance for marketers, not legal advice; check the primary source and note the
date read before acting.
