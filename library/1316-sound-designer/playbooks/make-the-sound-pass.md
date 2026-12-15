# Make the sound-pass

Read first, for any film. It runs the other playbooks in order.

**Trigger:** a `rough-cut` is signed (the picture is locked) and the
`generation-plan` assets of kind `voice`, `effects` and `music` are
accepted.
**Inputs:** `rough-cut` (shots, structure, `lengthSeconds`, `rhythm`,
`timelineRef`, `draftRef`); `generation-plan` (the audio assets, their
models, seeds and `accept` rows); `creative-brief`; `brand-guidelines`;
`arabic-brand-sheet` where the film speaks Arabic.
**Output:** a `sound-pass` ([template](../templates/sound-pass.md)).

## Steps

1. Read the rough cut whole: structure, the first two seconds, the
   beats, the end, the length. Done when you can say in one line where
   the sound must do work (the hook, the turn, the end).
2. Make the muted version of the plan: list what the sound carries
   (claims, numbers, names, the call to action). Done when each has a
   visible carrier or is sent back to the film editor
   ([sound off and silence](sound-off-and-silence.md)).
3. List every audio asset and its right: voice, effects, music. Done
   when each has a rights row
   ([rights](../frameworks/sound-rights-and-consent.md)).
4. Settle the voice: confirm the cast and the take per line
   ([cast](cast-a-brand-voice.md), [direct a take](direct-a-voice-take.md),
   [Arabic](spoken-arabic.md)). Done when each line has one accepted
   take, measured in seconds.
5. Fit the speech to the cut: place each line; list any line that
   overruns its slot. Done when no line overruns by more than 4 per
   cent, or the cut or the script is queried.
6. Settle the music and the grid ([music](music-for-the-piece.md),
   [grid](work-to-the-beat-grid.md)). Done when tempo, first beat and
   the cut frames on beats are written.
7. Spot and place effects ([effects](effects-to-picture.md)). Done when
   each effect has a frame, a layer and a level, and accents are 3 s
   apart or more.
8. Mix and measure the export ([mix](mix-the-piece.md)). Done when
   loudness and true peak are in the platform's target and the voice
   gap in speech is 12 dB or more.
9. Check on the phone's terms
   ([phone playback](../frameworks/phone-playback.md)) and write what
   was not checked ([final listen](final-listen.md)).
10. Name and reference the stems ([stems](stems-and-hand-off.md));
    run the [pre-hand-off check](../checklists/pre-handoff.md); hand to
    the `film-editor`.

## When a sound budget is stated: price the lines, hold a reserve

Method, in order:

1. List the lines the job can need: repair, recording, cast voice,
   licence, generated audio, mix. One row each, with its basis.
2. Price each from a source or mark it [unverified]. Never fill a row
   from memory; a row with no source is a quote to ask for.
3. Reserve rule: the lines add to at most 85 per cent of the budget;
   at least 15 per cent stays unspent for risk: a failed measure, a
   re-export, a late consent change. It never pays for a revision
   round: a second round is a priced change order
   ([owner terms](../owner-terms.md)).
4. Order the work against the days, with each decision a person must
   make dated first.

Worked example, invented: a bakery in Ajman, AED 3,200, two Reels,
one voice line from the owner's mother, a recorded phone clip.

| Line | Basis | AED |
|---|---|---|
| Repair of the phone clip | sheet line, repair pass [unverified] | 600 |
| Recording a cast voice | half-day studio quote [unverified] | 900 |
| Cast voice fee, two lines | agent quote [unverified] | 700 |
| Library music licence, online | licence price [unverified] | 450 |
| Generated effects, 10 of 10 s | USD 0.12 a minute [rate card] | 5 |
| Generated speech, 6 takes of 400 chars | USD 0.08 per 1,000 [rate card] | 7 |
| Total of lines | at most 85 per cent of 3,200 = 2,720 | 2,662 |
| Reserve | 3,200 - 2,662; 17 per cent | 538 |

Check: lines 2,662 are under 2,720, so the reserve (538) is over 480.
If a quote lifts a line, take it from the next line and say so; never
from the reserve. The rate card is `skills/costing-analyst`; AED 3.6725 a USD.

### When the budget is cut

Cut in this order and stop when the lines fit 85 per cent of the new
figure [judgment]:

1. Reuse before you remake: one music bed cut to each film, one
   effects set, one locked voice across the series.
2. Drop what no listener misses: custom stings, extra stems, a
   studio session where a library voice serves.
3. Cut revision rounds to the one the price includes, and say each
   further round or remake is a paid line.

Restate the real quote beside the hours offered: the hours for the
lines, with one round and with three; the allocation, which sums to the
hours offered; the share cut; and what is refused. A hearing or
amplifier risk is written to the creative director, who passes it on.
See [owner terms](../owner-terms.md).

Never cut: a rights row, the `arabic-editor` read of every spoken
line, the measured mix on the export, the reserve. If the cut leaves
a film without one of these, say which film and send the choice to
the Creative Director. Tell the client what changes and what is kept.

## Choosing

- A 15 to 30 s social film with one voice: run all ten steps; the
  budget block only when a sound budget is stated. Fits most briefs.
- A brief that is only a sound fix on a finished film: do not run
  the whole pass. Use [fix a bad sound](fix-a-bad-sound.md) or
  [repair dialogue](repair-dialogue.md); the full pass adds hours the
  brief did not buy.
- A sound-only spot: [radio and audio spot](radio-and-audio-spot.md);
  steps 2 and 5 of this pass do not apply (no picture to fit).
- A dubbed Arabic version of a film: [dub an Arabic
  film](dub-an-arabic-film.md); the pass holds only the ledger.
- A cinema trailer: [cinema trailer sound](cinema-trailer-sound.md);
  its loudness is a room, not a LUFS figure.
- A budget under about AED 2,000 for several films: reuse one bed
  and one cast voice (cut order above) rather than thinning the mix
  or the rights row. Thinning the check fits no brief.

## Decision points

- A line overruns its slot by more than 4 per cent: ask the copywriter
  for a shorter line or the editor for 3 to 6 frames; do not push speed.
- Music cannot sit on the grid without moving a cut by more than 3
  frames: ask the editor or take another track.
- A needed asset is missing or fails its `accept` rows: report to the
  `generation-specialist` with the fault name; ask for no paid request
  yourself.
- A voice or music item has no right on record: stop; ask the Director.
- The picture has a gap sound would paper over (a bad join): say so to
  the editor; do not hide it with a riser.
- The picture changes after hand-over: take the new `rough-cut`, list
  every shot whose in or out moved, and re-place only the lines,
  effects and music marks inside them. Re-fit the music tail, re-run
  the grid, re-measure the export. Stems and document go to a new
  version; the old one stays on file.

## Quality gate

The pre-hand-off check passes; the measured numbers are in the
document; no "heard" claim is made; the read-back
(`packages/audio-check`) is named.

## Failure modes

- Starting the mix before the voice is accepted: levels move, you remix.
- Letting music set the cut after the lock.
- Reporting "sounds good": say measured, or not checked.

**Effort:** a 15 to 30 s film, about 2 to 3 hours of work plus the
asset remakes the plan allows.

## Hand-in checklist for a level script

Read when a task is a script to level or normalise clips, apply gain to
a target, or any loudness script. The figure is only usable if the limit
it hides is stated. The README that goes with the script states:

1. The weighting used (K-weighting per ITU-R BS.1770 [unverified]; not
   read, so not cited in `sources.md`) and what the gate does.
2. That gain moves true peak by the same amount: a gain-only change
   that raises level needs a limiter or a peak check, and the log
   carries true peak beside loudness.
3. What is not done: overlap handling, true-peak limiting, dialogue
   gating, and anything else the script skips.
4. The cleaned rows (dropped, silent, unreadable files) and why.

Worked case, invented: a script lifts a quiet clip by 6 dB to the
target. Its true peak was -4 dBTP, so it leaves at +2 dBTP and clips.
The README says so; the script either limits, or lowers the lift until
the true peak is -1 dBTP or lower, and the log shows both figures.

## Peak ledger for a gain, a stem sum or a client note

Read when a gain, a stem sum or a client note ("make it louder", "match
spot B") touches level. A gain moves loudness and peak together; this
ledger shows both before you agree. Worked example:
[showroom spots](../examples/peak-ledger-showroom.md).

1. Tabulate each deliverable: integrated loudness, short-term maximum
   and true peak, measured on the export. If only a compressed file
   came, ask for the lossless master (a lossy file adds encoder delay
   and overshoot); write what was measured and on what. Done when
   every spot has three figures and a file type.
2. For every gain proposed: peak after = peak + gain. Run
   `node scripts/peak-ledger.mjs gain <peak> <gain> [ceiling]` and
   paste the output. The excess over the ceiling is the reduction a
   limiter must supply. When it is more than about 3 dB [judgment],
   it is a re-mix at stem level, not a repair: name the stem to
   lower. Never call it a click to fix. Done when each gain has a
   peak after and a verdict.
3. Worst case: stem peaks can coincide, so also run
   `peak-ledger.mjs sum <p1,p2,...>` over the stems: the worst-case
   stem sum. The voice stem alone understates the peak. Done when the
   sum is written beside the measured peak.
4. Read which measure the spec names (integrated, short-term maximum,
   momentary). A piece that meets only the integrated figure fails a
   short-term limit; say so and refuse the integrated-only argument.
   Remark any louder stretch with no voice. Done when the named
   measure is quoted from the spec.
5. After any limiting or stem change, measure again, loudness and true
   peak, and write a line "re-measured after the limit" with the
   figures. Done when that line is in the pass.
6. Mono fold: run `peak-ledger.mjs fold <correlation>` (10 log10 of
   (1 + rho) / 2 for equal channels); never estimate by eye. Done when
   the change in dB is written.
7. Recompute a client's quoted figure from the same measure before
   agreeing or refuting it. Done when the client's number and yours
   sit side by side, by the measure the spec names.

## Hand-in check

Ask before sending:

- Is every figure measured on the export, with its file type?
- Does each gain have a peak after, a worst-case stem sum and a
  re-measured line?
- Did I answer by the measure the spec names, not the easier one?
- Was one free revision used only for clear, workable feedback, with no
  line for it on the quote; is a rework a change order at cost sheet
  x 5, paid first (ledger 4gg, 4ea)?
- If I declined, is the reason one sentence, with the nearest workable
  alternative in the same reply (4gi)?
- Is anything for a person above me going to my manager first,
  not the owner?
