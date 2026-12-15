# Music-Led Editing

## Contents

- Track selection
- Timing analysis
- Beat mapping
- Commercial music
- Mix layout
- Quality checks

## Track Selection

Choose music for the story and audience before cutting tightly to it. For a short social ad, prefer a section that contains:

- an immediate hook or recognizable motif;
- a build or contrast before the main visual payoff;
- a strong downbeat/drop for the hero shot or human-energy moment;
- sustained energy through proof/variation shots;
- a phrase that can fade or resolve cleanly under the CTA.

Do not default to the loudest section. A useful 40-second selection often begins 8-16 seconds before a drop and ends before the next breakdown.

## Timing Analysis

Run:

```powershell
python scripts/analyze_music_timing.py track.mp3 --output-json work/music_timing.json
```

The report includes BPM candidates, strong onsets, and energy rises. Treat BPM as a candidate, not ground truth: syncopation, half-time percussion, and triplet patterns can create competing autocorrelation peaks. Verify the local onset spacing around the selected drop.

For long remixes:

1. Inspect the full waveform for builds, drops, breakdowns, and outros.
2. Analyze a 20-40 second region around the likely drop with `--start` and `--duration`.
3. Calculate the source start so the chosen source transient lands on the target timeline frame.
4. Keep the original tempo unless the user explicitly requests a creative tempo change.

## Beat Mapping

Map major events before minor cuts:

- first hook image;
- location reveal;
- face, DJ, drink, food, or product hero;
- speed-ramp acceleration and release;
- second escalation;
- CTA entrance and outro.

Use quarter-beat cuts for high-energy micro-montages, half-beat or full-beat cuts for normal social pacing, and multi-beat holds for reveals. Do not snap every cut when action continuity or subject readability needs more time.

If a new song has a different tempo from the existing edit:

- first align the hero drop and CTA;
- check whether existing cuts already land near half-beats;
- retime only visibly weak mismatches;
- rebuild per-beat intermediates when global retiming would create repeated frames or awkward speed changes.

## Commercial Music

Use a commercial song only from a user-provided local file or an authorized library source. Do not rip audio from streaming platforms.

For advertising, flag both:

- synchronization rights for pairing the composition with video;
- master-use rights for the specific recording/remix.

Do not assume possession of an MP3 grants campaign usage rights.

## Mix Layout

Recommended music-led timeline layout:

- `A1`: approved final mix, enabled;
- `A2`: selected/arranged music source, disabled;
- `A3`: sound design, disabled when baked into A1;
- `A4`: natural ambience, disabled when baked into A1;
- `A5`: full/raw music reference or previous version, disabled.

Keep all stems at 48 kHz. Use short fades at edit boundaries to prevent clicks. Keep impact effects below the musical transient unless the effect must lead the transition.

## Quality Checks

- Confirm the first audible beat is intentional.
- Verify hero visual events against rendered AAC audio, not only the source WAV.
- Reject clipped, harsh, phasey, obviously looped, or abruptly cut arrangements.
- Check the CTA remains readable and the music exit does not feel accidental.
- Measure loudness after the final mix and after the Resolve render.
