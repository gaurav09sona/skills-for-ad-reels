# Beat grid and sync

Read when music and picture must lock: a film cut to a track, a hit on
a join, a voice line on a reveal. The engine's grid and finder are in
`packages/studio/src/sound` (`grid.ts`, `finder.ts`); the edit suite
reads a grid from a file in `src/audio.ts`. The research note
`docs/research/s3-sound.md` holds what was measured.

## Time in frames

- At 30 fps one frame is 33.3 ms. The sync point is the peak (the
  transient), and it lands on the first frame of visible contact: the
  first frame the change can be seen, never the last blurred frame.
  A hit's onset may start 1 to 2 frames early (the engine's default
  is 1.5) only so that its peak lands on that frame. [judgment]
- Sound early is noticed at a shorter offset than sound late: about
  45 ms early against 125 ms late for detectability, and a narrower
  recommended zone of +25 ms to -100 ms [S38]. Convert both to frames
  at the film's rate with `scripts/sync-window.mjs <fps>` and write
  the window on the cue row. Aim for the contact frame; the late
  allowance is not a target. Method:
  [effects to picture](../playbooks/effects-to-picture.md).
- A beat falls at `round(n x 60 x fps / bpm + offset)` computed from
  the exact time, so rounding never accumulates: at any tempo from 60
  to 180 and 24, 25, 30 or 60 fps the error of every beat is at most
  half a frame. At 120 bpm and 30 fps a beat is every 15 frames; at 92
  bpm it is 19.57, so beats fall on 20, 39, 59 and so on. [engine test]
- Snap a cut to a beat within 2 frames; cuts under 8 frames apart at
  30 fps are flagged as too dense. [engine]
- Swing delays the off beats by up to 30 per cent of a subdivision.

## Getting a grid

1. Best: the track was made to a stated tempo and you hold the number
   (a composition plan, a library file with its bpm). Done when the
   bpm is written in the `sound-pass`.
2. Otherwise measure it: the engine's finder (spectral flux, tempo by
   autocorrelation, dynamic-programming beats) or the edit suite's
   `beatGrid(file)`, which returns bpm, first beat, beats and a
   confidence. The scale is not documented in this pack's sources;
   figures met here are 6 to 7 for a clear grid and 1.3 for a weak
   one. Treat a low figure as no grid, and a high figure as proof of
   nothing: a half-tempo read can score high. [unverified]
3. The finder was tested on click tracks only; soft or syncopated music
   may give half or double the tempo, or lose the offset. Check three
   beats by eye against the waveform and the hits. [engine note]
4. A generated track is asked at a bpm in the prompt, but the result is
   not exact; measure it and record the measured tempo, not the asked.
   [judgment]

## Who moves what

- The cut is the film editor's. You send the grid (bpm, first beat,
  beat frames) as an aid; the editor moves cuts to the beats that
  matter. Ask for a cut moved by 1 to 3 frames before you bend music.
- Music is stretched only within about 3 per cent of its tempo, a
  tempo change you can not hear; beyond that, choose another track or
  make a cut at a bar line. [judgment]
- A voice line never moves to fit a beat: the beat moves, or the line
  is placed on the nearest beat before it.
- Hits and risers land on the grid: a riser ends on the reveal frame;
  its start is the reveal minus its length.

## Ends and loops

- The music ends on a beat or a bar line, with a tail of 0.5 to 1.5 s,
  or fades over 15 to 45 frames. A hard cut mid-bar is heard.
- A film of N seconds needs a track of at least N plus a tail; ask for
  that length rather than trimming a longer track. For the loop of a
  short track, loop at a bar line and crossfade 2 s apart. [judgment]

## Choosing

- A track with a steady tempo: fit cuts to the grid and keep the
  tempo; do not stretch. A track with a tempo drift: map it by
  hand or choose another; a rigid grid on a drifting track slips.
- A cut off the grid by more than 3 frames: ask the editor, never bend
  the music; a small move (1 to 3 frames) fits a hit with a lead.
- A loop for an in-store screen: end on a pause, crossfade the loop
  point; a hard loop clicks.
- A picture frame rate change: re-derive the grid at the new rate;
  scaling the old frame numbers fails.

## Limits in a broadcast chain (EBU R 37)

Read before a master goes to a broadcaster or station. The 45 ms and
125 ms above say when a viewer notices; these say what a chain may
spend. Sound before picture is "early", after is "late". [S35007]

- Per stage (our export, a station's ingest, each hop): within 5 ms
  early to 15 ms late. [S35007]
- At the output meant for emission, end to end: at most 40 ms early
  and 60 ms late. [S35007]
- Measured on the blip (1 kHz tone, one frame) and flash (white
  field, one frame) of a clock header; keep them in files. Keep
  sound and picture coincident in the file: never advance or retard
  the sound for a later stage's delay. [S35007]
- A finished file whose measured offset is inside the end-to-end
  range needs no correction, even if over 15 ms late: leave it, write
  the figure on the delivery note and tell the next stage how much of
  the 60 ms it has used. A file outside it is fixed at the source
  edit, by moving sound, never by a retime. [S35007] [judgment]
- Our own stage: read the offset of the export against the 5 and 15
  ms limits; over them is our fault, under them is correct.
- Frames: at 25 fps one frame is 40 ms, so a one-frame error already
  reaches the whole early limit; at 30 fps 33.3 ms. A shift is made
  in samples (1 ms is 48 samples at 48 kHz), not in whole frames.
  [judgment]

## Failure modes

- A tempo read as half or double: every cut seems off by a half beat.
- Grid from the first drum hit, not the first beat of the bar.
- A cut dense with beats: the film reads as a metronome; cut on every
  second or fourth beat.
- A drifting grid in a live-played track: check the end, not only the
  start.

Mini-example: track at 100 bpm, 30 fps: a beat every 18 frames. The
reveal sits at frame 126, which is beat 7 exactly; the riser (36
frames) therefore starts at frame 90, and the film editor keeps the cut
on 126.
