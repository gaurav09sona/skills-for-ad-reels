# Work to the beat grid

Read when the film is cut to music or music must land on key frames.

**Trigger:** a `rough-cut` with `rhythm` set to a tempo, or a track
chosen for the film.
**Inputs:** `rough-cut` (`shots` in and out, `timelineRef`), the track.
**Output:** a grid line in the `music` row (bpm, first beat frame, beat
frames of the cuts) and a list of cuts to nudge.

## Steps

1. Get the tempo: the number you hold, or measure it with the finder
   or the edit suite's `beatGrid`. Done when bpm, first beat and a
   confidence are written; a confidence never settles half or double.
   ([beat grid](../frameworks/beat-grid-and-sync.md))
2. Check three beats against the waveform; check the last beat as well
   as the first. Done when the two ends agree within 1 frame.
3. Compute the beat frames at the film's frame rate from the exact time.
   Done when the list covers the film's length.
4. Compare each cut with its nearest beat. A cut within 2 frames is on
   the beat. Done when you hold a list of cuts off the beat with the
   distance in frames.
5. Choose what matters: the hook cut, the reveal, the end. Done when
   those are on a beat or the film editor gives a reason.
6. Send the editor the list: nudge cuts of 1 to 3 frames only where
   the picture allows; do not ask for a cut that breaks a shot.
7. Place riser, hit and tail on the grid; the riser ends on the reveal
   frame.

## Decision points

- Half or double tempo suspected: test both on a clear drum hit.
- More than a quarter of cuts off the beat: the track does not fit;
  choose another or use a lower density (cut on every second beat).
- A cut that cannot move: move the music by a bar, not by a stretch.
- Music not played to a clock (live, rubato): no grid; cut to phrases.

## Choosing

- A track with a steady, measured tempo: grid it; nudge 1 to 3 frames
  where the picture allows. Fits music-led cuts and montages.
- More than a quarter of cuts off the beat: cut on every second beat
  or choose another track; nudging every cut breaks shots.
- Live or rubato music: no grid; cut to phrases and place the hits
  by ear-free measure (peak times from the waveform).
- A cut that cannot move: move the music by a bar, not stretch it;
  a stretch changes pitch or artefacts.
- Half or double tempo in doubt: test both on a clear drum hit before
  trusting the finder's confidence.

## Failure modes

- A grid from the wrong first beat: everything is off by a fixed
  amount.
- Rounding beats frame by frame instead of from the exact time: drift.
- Asking the editor to cut on the beat after picture lock without a
  list of the specific cuts.

**Effort:** 15 to 30 minutes.
