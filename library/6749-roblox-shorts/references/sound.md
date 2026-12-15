# Sound

Read this after the picture times are anchored. Make all sound in code, for example a Python program
with numpy run with uv at 48 kHz, kept in the short's project. Keep every cue in `cues.json`, such as
`{ "film_end": 39.85, "total": 40.40, "music_cuts": [24.0, 32.6], "cues": [{ "t": 18.8, "sfx": "slam", "gain_db": -12 }] }`.
The film page loads the same file, so picture and sound share one list.

## Music

A synthesized chiptune, the bleepy music of old game consoles, at 150 bpm on an eighth-note grid: a
pulse lead at 25 % duty (the wave is high a quarter of the time, which sounds thin and bright), a
triangle bass jumping octaves, square arpeggios and synthesized kick, snare and hat. Use three sections split by
hard cuts at the turns:

1. A major section up to the kid's turn.
2. A higher, busier section with arpeggios through the montage and the win.
3. A minor section with kick only after the second turn.

Put 30 ms fades on every edge and a low-pass at about 7 kHz so it never fights the voice.

## Effects

| Effect | Recipe | Use |
| --- | --- | --- |
| Whoosh | 0.42 s of noise through a low-pass sweeping 300 to 4300 Hz | Cards and moves |
| Pop | A sweep from 1100 to 260 Hz in 0.11 s with a click | Cards and interface |
| Poof | Noise falling from 2500 to 400 Hz plus a thump from 160 to 60 Hz | Dust puffs and respawn |
| Coin | A square wave on A5 then D6 | Counter steps |
| Boing | A sine from 200 to 460 Hz with a 16 Hz wobble | Jumps |
| Slam | A sine from 110 to 38 Hz with a noise crack, soft clipped | Impacts and stamps |
| Tap | High-passed noise plus a short low tone | Light taps and quick landings |
| Glint | Four high sines, staggered | Sunglasses, a special item |
| Horn | A saw near 420 to 540 Hz with a 30 Hz vibrato | Party horn on the win |
| Sting | A detuned square chord, 0.9 s | Turns and "Wait... what?" |
| Rewind | A saw falling from 1400 Hz with a 9 Hz wobble, plus noise | The rewind |
| Glitch | Short square bursts of 12 to 30 ms | Lag moments |
| Click | 30 ms of high-passed noise | Button press |
| Cash | Coin plus noise | A price joke on a shop card |
| Spark | Noise crackles plus a 120 Hz buzz | The cable plugging into the router on the turn |

Peak-normalise each effect when you make it, so its gain in dB equals its peak. Place each effect so
its loudest sample lands on its cue frame, not its start.

## Mix

1. Set the voice peak at -3 dBFS (decibels below the loudest level a digital file can hold) and measure its loudness only where it is above -40 dB.
2. Set the music 19 dB under the voice.
3. Set each effect 12 dB under the voice's loudness from step 1 when it overlaps a word, and 4 dB under in the gaps, never above -3 dBFS.
4. **Voice margin:** for every line, compare the voice with music plus effects over the same span. Aim for 15.5 dB so the delivered margin stays at or above 15 dB. While a line is under 15.5 dB, lower its overlapping effects by 2 dB and lower the music by 1.5 dB inside it, up to 8 rounds. Report each line's margin, the minimum and the median.
5. Sum, limit peaks to -1 dBFS, then run FFmpeg's `loudnorm` in two passes. LUFS measures loudness as people hear it, TP is the true peak and LRA the loudness range. Pass 1 measures with `loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json`. Pass 2 applies `loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=<i>:measured_TP=<tp>:measured_LRA=<lra>:measured_thresh=<thresh>:offset=<offset>:linear=true` followed by `-ar 48000`, because the filter works at 192 kHz. If the output says `normalization_type` is `dynamic`, linear mode was refused, so lower the target or the peaks and run again.
6. Measure again after the AAC encode and report the final loudness and true peak.

Cut the music hard at both turns, and stop everything for the rewind sound.
