# Open audio tools: FFmpeg options, Python audio, open DAWs

Verified: 2026-12-13

Read when a sound job must be run or measured with free tools: a
loudness read, a two-pass normalise, a duck, a silence map, a
downmix, a phase check, a script that measures a folder. The `ffmpeg`
pack covers the program itself; this file is the audio filter reference
at option level and the Python side. Every command here was run on
FFmpeg 6.1.1 or Python 3.13 unless it says not run.

## What a top practitioner holds

- A filter's options are the contract. Read them in the manual [S6905]
  and on the installed build (`ffmpeg -h filter=<name>`): a build can be
  older than the manual. Run here: `afir` in 6.1.1 has no `irnorm`
  option that the current manual lists.
- Measure with two tools when it matters: FFmpeg `ebur128` and
  pyloudnorm agreed within 0.1 LU on the same file here (-30.0 against
  -30.01 LUFS on an invented 20 s voice).
- Scripts beat clicks for batches: a folder of 40 spots gets one
  loudness table, not 40 meter windows.

## FFmpeg audio filters at option level

Loudness
- `ebur128=peak=true` logs momentary, short-term, integrated and range;
  needs double-precision input and converts it itself [S6905]. Add
  `-f null -` to read only.
- `loudnorm`: `I` target (range -70 to -5, default -24), `LRA`
  (1 to 50, default 7), `TP` (-9 to 0, default -2), the `measured_*`
  group plus `offset`, `linear`, `dual_mono`, `print_format=json`
  [S6905]. In dynamic mode it upsamples to 192 kHz, so set `-ar`
  yourself. `linear=true` needs the four measured values and reverts to
  dynamic if the target LRA is below the source LRA or the gain would
  push the true peak over `TP` [S6905]. Run here: a two-pass run on a
  voice with PLR 16.5 and target -16 at TP -1.5 gave -16.6 LUFS, not
  -16: it had reverted ([mastering chain](mastering-chain.md)).
- `volumedetect` reads mean and max volume (sample peak); `astats`
  reads RMS, peak, crest factor, DC offset.

Dynamics and tone
- `acompressor` and `sidechaincompress`: `threshold` is linear (0.001 to
  1, default 0.125), `ratio`, `attack`, `release` in ms, `makeup`; the
  second input keys the first [S6905]. `alimiter limit` is linear;
  `level=disabled` stops its auto level.
- `equalizer f= t=q w= g=` (a bell), `highpass`, `lowpass`, `deesser`,
  `agate`, `speechnorm`, `dynaudnorm`.

Repair
- `adeclick` (window 10 to 100 ms, overlap 50 to 95%, `arorder` as a
  percent of the window, `threshold`, `burst`, `method`), `adeclip`,
  `afftdn nr nf nt=w` (use `nt=w` for white-ish noise), `anlmdn`,
  `arnndn` (needs a model file, not run: no model here) [S6905].
  Measures are in
  [spectral repair](spectral-repair-and-restoration.md).

Timing, space and routing
- `adelay=17S` delays by 17 samples (the `S` suffix, run here); a plain
  number is milliseconds. `silencedetect=noise=-45dB:d=0.3` prints
  `silence_start` and `silence_end` in seconds [S6905].
- `aphasemeter` reads phase correlation (-1 to +1); to read values,
  write them with `ametadata=mode=print:key=lavfi.aphasemeter.phase:file=x`.
- `amix=inputs=2:normalize=0` sums without the 1 over N scaling that the
  default applies; `amerge` and `pan` build a downmix; `aecho` is a
  simple echo and not a reverb; `afir` convolves
  ([mix space](mix-space-and-buses.md)).
- `sofalizer` renders binaural from a SOFA file; no SOFA file was
  available here, so it was not run.

## Python audio

Run here: `pip install pyloudnorm librosa soundfile scipy pedalboard`,
all installed on the build host.
- soundfile (read and write WAV, FLAC, with `subtype='PCM_24'`)
  [S6928]; no chunk writing for bext.
- pyloudnorm: `Meter(rate).integrated_loudness(data)` implements
  BS.1770-4 [S6926] (superseded by BS.1770-5, 11/2023 [S40204]);
  `normalize.loudness` applies the gain; clipping after gain is the
  caller's job.
- librosa: `stft`/`istft` (a time-frequency mask), `pyin` pitch
  tracker, onset strength [S6927]. `pyin` read a set of pure tones
  within +5 cents of the true pitch here
  ([chant and singing](chant-and-singing.md)).
- scipy: `signal.correlate` (offsets), `butter` and `sosfilt` (bands),
  `fftconvolve` (a reverb by impulse response).
- Pedalboard: see [plugin chains](plugin-chains.md); GPL-3.0.

Batch loudness (the shape; the agent writes it fresh each time):

```python
import soundfile as sf, pyloudnorm as pyln, pathlib
for p in sorted(pathlib.Path("spots").glob("*.wav")):
    x, r = sf.read(p)
    print(p.name, round(pyln.Meter(r).integrated_loudness(x), 1))
```

## Open DAWs and editors

- Audacity: "Free, Open Source Audio Editor and Recorder" on its own site
  [S6938]; a good editor for cut, label, noise profile and export; no
  bus or automation depth for a film mix.
- Ardour: a multitrack recorder and mixer with its own site [S6937];
  its licence and price were not read here [unverified]; buses and
  automation exist, and the learning cost is high. [judgment]
- Reaper: not free; it has a 60-day full evaluation and tiered licences
  whose prices are read on the day [S6939].
  Needs the owner. Its user guide is on its own site [S6940].
- Others (Pro Tools, Fairlight in Resolve, Logic, Nuendo) are paid or
  bundled with video tools; hand-over routes only, see
  [DAW hand-over reference](daw-handover-reference.md).

## Choosing

- FFmpeg fits a measured, scripted job on one file or a folder; Python
  fits analysis (offset, bands, pitch) and a custom report; an open DAW
  fits a human edit with a screen and ears; none replaces a dubbing mixer
  on a feature.
- pyloudnorm fits a batch table; `ebur128` fits a one-off and a
  true-peak read; `loudnorm` fits a delivery file.
- Not run here and why: `arnndn` (no model), `sofalizer` (no SOFA
  file), Ardour and Audacity (no display in this host).

## Hand-in and gate

Hand in: the command or script, the build version, the input and output
measures. Gate: the command runs on the build named; every option exists in
`-h filter=`; output measured with a second tool for a delivery file.

Sources: [S6905][S6926][S6927][S6928][S6937][S6938][S6939][S6940].
