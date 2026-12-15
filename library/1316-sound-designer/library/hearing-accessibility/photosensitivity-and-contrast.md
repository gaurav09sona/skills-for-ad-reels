# Flashes and text contrast on film: two visual measures at the mix

Read when a cut has strobes, lightning, camera flashes, a flashing
call-to-action or light text over a changing picture. The editor's own
pack holds the full cut method; this file gives the measures the sound
designer meets at the mix, where a beat-synced flash is added. Verified:
2026-12-14. Tags: [S#] source; [judgment]; [run here]; [not run].

## What was run, and what was not

- Run here: two synthetic clips (30 fps, 3 s), a square-wave luma flash at
  4 Hz and at 2 Hz, measured with `signalstats` (mean luma per frame) and a
  10 per cent relative-luminance threshold. 4 Hz gave 24 transitions in
  3 s, eight a second, four flashes a second: fail. 2 Hz gave 12
  transitions, four a second, two flashes: pass.
- Run here: WCAG contrast ratios by the specification's formula
  (Python 3.11): white on black 21; white on #C9A24B (a gold) 2.40; white
  on #7A5C12 (a dark gold) 6.24; black on the gold 8.75; white on #777777
  4.48 (fails 4.5); white on #767676 4.54 (passes).
- Not run: the full flash test of the spec (red flash, the area limit)
  and Harding or other analyser software. Use a real analyser before a
  claim, and never state compliance.

## 1. Flashes

- Thresholds (WCAG 2.2, 2.3.1, Level A): no more than three flashes in
  any one-second period, or the flashes are below the general and red
  flash thresholds [S7440]. A general flash is a pair of opposing changes
  of relative luminance of 10 per cent or more of the maximum, where the
  darker image is below 0.80 [S7440]. A red flash is an opposing pair
  involving saturated red [S7440]. The area test: flashes occupying no
  more than a quarter of any 10-degree field; a 341 by 256 pixel rectangle
  on a 1024 by 768 screen estimates that field [S7440].
- The strict technique: no more than three flashes in a second at any
  size, which is easier to test; seven transitions would be 3.5 flashes
  (over the limit), six is three [S7444].
- Method (screen): mean luma per frame, count opposing pairs of 10 per
  cent or more per second; or count by eye on the waveform. The count
  script is `quality-reviewer/scripts/flash-window.mjs` (fps, then the
  frame number of each flash). Run on the platform's processed file.
- Rule [judgment]: sound is a trigger, not a cure. A bass hit with a
  white flash on each beat at 140 beats per minute is 2.3 flashes a
  second: pass on count, but plan rests; at 200 per minute it is 3.3: fail.
  Move the flash off alternate beats before the cut is locked.
- Typical sources: a lightning plate, a camera-flash montage, a strobing
  club scene, an LED screen shot at the wrong shutter, a generated clip
  with unstable light ([metrics](
../../../generation-specialist/library/open-generation/generation-metrics.md)).

Trap: the platform's re-encode can change flashes (frame-rate conversion
doubles or halves transitions). Test the delivered file.
Trap: a clean count does not clear a red flash or a large saturated
pattern; escalate those to the reviewer.

## 2. Text contrast on film

- Contrast (minimum) for text and images of text: at least 4.5:1, and
  3:1 for large-scale text (18 point, or 14 point bold) [S7440]. The web
  rule is the pack's measure for on-screen titles too [judgment]: a title
  is read in a second, so use the stricter value.
- Method: sample the title colour and the picture colour behind it at
  the worst frame (bright sky behind white text), compute the ratio. Over
  a moving picture, test the brightest and the darkest frame the text
  crosses, or put a soft scrim behind it.
- Run here: a brand gold under white text fails at 2.40; darken the gold
  to #7A5C12 for text (6.24) or put the text in black on the gold (8.75).
- Rule [judgment]: captions get their own box or an outline, never the
  picture alone; Arabic letters have fine joins that vanish at low
  contrast and thin weights.

## 3. Choosing

- The count method fits: any cut with strobes and beat-synced flashes;
  it does not fit proving safety, which needs an analyser and a reviewer.
- A contrast sample fits: titles and captions over a still or slow
  picture; for a moving picture use a scrim, because one frame lies.
- The strict "three flashes in any size" rule fits: a brief that must
  stay safe without a test; it costs creative freedom of fast cutting.
- Keeping a fast strobe fits: only a genre film with a warning card and
  the client's written decision, never a plain commercial.
