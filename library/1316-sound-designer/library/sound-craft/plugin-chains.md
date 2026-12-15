# Plugin chains: EQ, de-esser, compressor, limiter

Verified: 2026-12-13

Read when a chain must be specified, run or checked: for a voice, a
music bus or a master. The reasons for the order are in
[mix space and buses](mix-space-and-buses.md) and
[mastering chain](mastering-chain.md). This file gives the start
settings, the open way to run each stage (FFmpeg filters, a Python
host) and what to hand a person with a paid suite. Numbers are
starting points to be measured. [judgment]

## What a top practitioner holds

- Order carries meaning: subtract before you compress (cut what you
  do not want so the compressor does not react to it), add after
  (presence boosts), limit last. A de-esser sits before the
  compressor, because compression lifts sibilance.
- A stage is judged by what it measures, not by its name. After each
  stage read loudness and peak ([S6901]); a compressor with makeup gain
  can raise the peak-to-loudness ratio instead of lowering it.
- Fast peaks need a fast tool. Run here (an invented 30 s speech-like
  signal, PLR 16.2 dB): a 15 ms attack and 3:1 left the peaks through
  and the ratio went up to 18.3 dB with +2 dB makeup. A limiter or a
  0.5 to 1 ms attack handles brief peaks; slower attacks suit gluing.

## Voice chain (start)

1. High-pass 80 Hz male, 100 Hz female, 12 dB per octave.
2. Cut 200 to 400 Hz by 2 dB if boxy, wide.
3. De-esser: detect 5 to 8 kHz, 3 to 6 dB at the loudest sibilants.
4. Compressor: 3:1, threshold so 3 to 6 dB of reduction, attack 10 to
   20 ms, release 100 to 200 ms.
5. Presence 2 to 4 kHz, +1 to 3 dB, wide.
6. Limiter, only on the master or the final stem print. Not on the voice
   bus ([mix space](mix-space-and-buses.md)).

Open run in FFmpeg 6.1.1 (all real filters, one command):

```
highpass=f=80:poles=2,
equalizer=f=300:t=q:w=1:g=-2,
equalizer=f=3000:t=q:w=0.8:g=2,
deesser=i=0.4:m=0.5:f=0.5:s=o,
acompressor=threshold=0.063:ratio=3:attack=15:release=150:makeup=2,
alimiter=limit=0.89:attack=5:release=60:level=disabled
```

Joined by commas on one line this ran without error on the invented
voice: loudness -22.2 to -20.8 LUFS, sample peak -6.0 to -2.5 dBFS,
true peak -2.4 dBTP, PLR 16.2 to 18.3 dB. Filter options (`threshold`
is a linear amplitude, 0.063 is -24 dBFS; `alimiter limit` is linear,
0.89 is -1 dBFS) are in the filter manual [S6905]. Trap: reading
`threshold=0.063` as a dB value.

## Music bus (start)

- High-pass 30 to 40 Hz, a wide dip at 2 to 3 kHz of 2 to 4 dB under
  speech ([hearing, masking and phase](hearing-masking-and-phase.md)).
- Glue compression 1.5:1 to 2:1, attack 30 ms, release 200 ms, under
  2 dB.
- Keyed from the voice for the duck; see
  [levels](../../frameworks/levels-ducking-and-bands.md).
- No limiter on the bus.

## Effects and ambience (start)

- Effects: high-pass 100 to 200 Hz except for an impact; a fast
  compressor only on a hit that peaks above its neighbours.
- Ambience: low-pass 8 to 10 kHz and high-pass 60 Hz so the bed sits
  behind the voice; no compressor.

## Master (start)

Per [mastering chain](mastering-chain.md): measure, tone only if
needed, light glue, limiter with a ceiling set from the destination.

## Running chains in Python

- Spotify's Pedalboard (GPL-3.0 licence badge on its page [S6929])
  hosts VST3 and Audio Unit plugins and has built-in compressor,
  limiter, equalisers and reverb [S6929]. Because it is GPL-3.0, a
  product that ships it is bound by the licence; internal use to
  measure and render is the agency's own use. Check with the owner
  before bundling it in anything delivered.
- Run here (pedalboard 0.9.26): a `Limiter(threshold_db=-1.0)` on a
  signal 2 dB over full scale returned a sample peak of 0.0 dBFS and a
  louder result (-12.9 LUFS) than the -16 LUFS asked, so it behaves as a
  maximiser, not a ceiling. After any plugin limiter, measure.
  A ceiling comes from a measured pass, for example `alimiter`.

## Paid suites (needs the owner)

Waves, FabFilter, iZotope and similar suites: the agent names the
stage and the numbers, and a person with the suite sets them. Nothing is
bought here. Name each stage by its function and give the figures above;
do not name a preset.

## Choosing

- FFmpeg filters fit batch work, a measured pass the agent runs, a
  render on the host; a Python host fits a chain that needs a
  neural or custom stage and a listening script; a person's suite fits
  a hero film with subtle tonal work by ear.
- A compressor fits a voice that varies in level within a line; clip
  gain fits one that varies between lines
  ([dialogue premix](dialogue-premix.md)); a limiter fits
  a master peak only.
- A de-esser fits a bright, close voice; a dynamic equaliser fits
  a voice whose sibilance moves with its pitch; a static cut fits
  one hot word.

## Worked example, invented

Hatta Honey House, voice-over, bright microphone, 45 s. Spectrum shows
a hot band at 6.5 kHz. Chain: high-pass 80 Hz, de-esser at 6.5 kHz 4
dB, compressor 3:1 with 1 ms attack for the plosive peaks, presence +1.5
dB at 3 kHz, loudness -15 LUFS before music. The measured gain
reduction at the loudest word is 4.2 dB and the sibilant band reads 3.8
dB lower; the chain is signed.

## Hand-in and gate

Hand in: the chain by stage and number, the loudness, peak and PLR
before and after each stage that changed them. Gate: no stage raises the
peak above the destination ceiling; the voice has no limiter before the
master; each number measured, none assumed.

Sources: [S6901][S6905][S6929]. Guidance for sound craft only.
