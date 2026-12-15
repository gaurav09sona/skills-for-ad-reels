# Final read-back

Read before handing over, to say truthfully what was measured and
what was read back. You do not hear, and nobody is asked to listen
(`LEDGER.md` 4er): a model reads numbers, spectra and transcripts,
and the read-back below stands in for the ear. Never write "heard".

**Trigger:** the mix is exported.
**Inputs:** the export, the stems, the `sound-pass` so far.
**Output:** the `mix` section's checks and the read-back result.

## Steps

1. Run the numbers on the export: integrated loudness, short-term
   maximum, true peak, loudness range for long films, the voice gap in
   speech, the mono fold. Done when each is a number in the pass.
2. Run the transcript check: speech-to-text on the export against the
   script, word by word. Done when every difference is explained or
   fixed.
3. Run it again on a phone-speaker fold-down (band-limited, mono, at
   a quiet level) and on the earphone-level mix. Done when the word
   error rate of each is within 2 points of the full mix.
4. Run the band check: stem energy under 200 Hz and above 5 kHz; a
   meaning carried under 200 Hz is flagged.
5. Run the continuity check: the level of each line against its
   neighbours, the seams of every loop, the first and last 0.5 s.
6. For Arabic, the reader panel judges the transcript's meaning and
   dialect against the script (see the
   `docs/standards/automated-review.md`);
   a licensed track is read against the brief by its licence line.
7. Hand the results to the `quality-reviewer` and mark them in the
   pass: "read back by speech-to-text, measured", with the date.

## Decision points

- All numbers pass and the read-back matches: say "measured and read
  back", never "heard".
- A number passes but the transcript differs: the transcript wins.
- Read-back fails and cannot be fixed: the line is avoided or left
  out, and the client is told which and why.
- A paid broadcast spot: the read-back above is the gate; the spot
  is `held: read-back` until it is on record.

## Choosing

- A spoken Arabic or bilingual film: all seven steps, transcript on
  the full mix and the phone fold. The transcript is the gate.
- A music-only or effects-only piece: skip steps 2 and 3; run the
  numbers, the band check and the seams. A transcript check on no
  speech returns nothing and proves nothing.
- A paid broadcast spot: the gate is the read-back on record; hold
  the spot until it is. A social post may ship with a `not checked` list.
- A quick repair under an hour: steps 1 and 2 only, and say the rest
  was not run.
- Word error within 2 points of the full mix: the phone fold passes;
  a larger gap names a band or a level fault, not a reason to ship.

## Failure modes

- Reading a pass as "heard".
- Checking the first ten seconds only.
- Measuring the timeline, not the export.

**Effort:** 15 minutes.
