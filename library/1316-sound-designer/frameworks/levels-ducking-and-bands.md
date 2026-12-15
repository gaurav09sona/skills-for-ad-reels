# Levels, ducking and bands

Read when setting the numbers of a mix. The standing detail (gain
staging, equalisation, compression, loudness by destination) is in
[video-editing](../../video-editing/SKILL.md) `mixing-and-loudness.md`
and `loudness-standards.md`; this file adds what a sound designer does
on top of them and where a generated voice changes the rule. Numbers
are starting points. [judgment]

## Reference order

1. Clean, level and set the voice first. Voice stem at about -14 to -15
   LUFS for a -14 LUFS social mix; speech short-term loudness within 3
   LU across the film.
2. Add the bed, then effects. Duck, equalise, limit, then measure the
   export and correct.

## Gaps against the voice (short-term loudness)

- Music under speech after ducking: 12 to 18 dB below the voice; a
  music-led spot with one line of speech 8 to 10 dB.
- Music unducked, between lines: 6 to 8 dB below the voice; never above
  the voice.
- Accent effects 6 to 10 dB below the voice; beds 20 to 30 dB below.
- If the measured gap in speech is under 12 dB, lower the music first.

## Sum before duck

Two steady levels combine as 10 log10 (10^(a/10) + 10^(b/10)); a
plain sum of dB is wrong. Order of a level plan: write the unducked
sum of voice and music, then the level change the gap rule needs, then
the duck. The duck is judged against the unducked sum. [judgment]

Worked case, invented: voice -20, music -22. Sum = 10 log10 (0.0100 +
0.0063) = about -17.9, so the mix reads 2 dB louder than the voice
and the gap is 2 dB. The gap rule (12 dB in speech) puts music at -32,
a 10 dB cut from -22. Between lines it sits 6 dB under the voice, -26:
a 4 dB cut. The duck is then -26 to -32, 6 dB, inside the 6 to 12 dB
range. Speech now reads 10 log10 (0.0100 + 0.00063) = about -19.7.

Peak: gain moves true peak by the same amount. A change that raises
level needs a limiter or a peak check; see the hand-in checklist for a
level script in [make the sound-pass](../playbooks/make-the-sound-pass.md).

## The duck in this engine

The engine's mix plan writes a gain curve from the speech windows. It
is not a side-chain compressor. Depth 6 to 12 dB, default 8; ramp down
starts 3 to 6 frames before a window (default 4); ramp up ends 12 to 24
frames after it (default 18); windows less than 0.6 s apart are joined.
It also cuts the music below 100 to 200 Hz inside the speech windows
(default 150). Voice stays 16 dB over the music in speech by default
and the plan warns below 12 dB. Limiter at -8 dBFS, then two loudness
passes to the targets.
Ducking measured on made signals sat within 1 dB of the stated depth;
real recorded speech was not tested. [engine note]

## Generated voice: what changes

- Generated speech arrives clean, with no room and no noise floor. Add
  the bed's room, a little ambience or a very short reverb to place the
  voice in the picture; a dry voice over an outdoor shot sounds pasted.
- High-pass at 80 to 100 Hz; check 5 to 8 kHz for harshness on sibilant
  lines, and cut 2 to 3 dB wide if so. A de-esser only on proof.
- Compression: 2:1, at most 3 to 4 dB of reduction; generated speech
  is already even. More flattens it.
- Level lines made apart to one loudness before any bus processing;
  takes from different requests often differ by 2 to 4 LU. [judgment]

## Music: carve and fit

- One wide cut of 3 dB at 2 to 4 kHz under speech; a low cut at 150
  Hz in speech windows.
- Generated music is often loud and dense in the mids. Leave the voice
  space by choosing a sparser prompt before you fight it with EQ.

## Targets and the export

- Social and web: about -14 LUFS integrated, true peak -1 dBTP or
  lower. [judgment] A music platform normalises at -14 LUFS and asks for
  true peak under -2 dB when a master is louder. [S13] For broadcast
  and other destinations take the target from the destination's
  written specification, never from this file.
- A video platform applies its own stable-volume balancing on playback,
  which a viewer may turn off; do not mix against it. [S16]
- Measure the exported file with a BS.1770 meter; encoding adds up to
  1 dB overshoot. If off by under 1 LU, change the final gain; by more,
  revisit the mix.
- Stems at -6 dBFS peak or lower before the bus.

## Loudness range and mono fold-down

- Loudness range (LRA, in LU) is the spread of short-term loudness
  across the piece; heavy compression shrinks it. Record it with every
  export. Speech films: keep it under about 15 LU. A sound-only film
  for a craft entry keeps 10 LU or more. [judgment]
- Mono fold: sum the channels and measure again. Loudness may drop
  by 3 LU or less on the whole piece, and a centre line by under
  3 dB. A correlation meter that goes negative means a phase fault:
  find the stereo widener or the out-of-phase layer.
- Cinema numbers (calibrated room, Leq(m)) are in
  [trailer and theatrical sound](trailer-and-theatrical-sound.md) and
  apply only to a cinema job. A social piece takes its network's own
  loudness and delivery profile from `packages/delivery-profiles`.

## Which gap applies

- 12 dB or more, voice over music in speech: every film, spot and
  audio ad meant for phones, speakers, radio or a lobby, where the
  music is a bed. Check it at low volume. [judgment]
- 6 dB or more: only a cinema trailer's Act III, in a calibrated
  room, at the lines (see the trailer file). Act I keeps 12 to 18 dB.
- Method: name where it plays first; a piece that can reach a phone
  takes 12.

## When asked for louder

A request to mix hotter "to stand out" (say -9 LUFS) is declined with
the reason: a platform that normalises plays it down to its own level
and keeps the squashed dynamics and the distortion, and a phone speaker
adds its own. Mix to the target; win attention with the first two
seconds and a clear voice, not level. Where a platform's playback level
is not published, say "not confirmed". [judgment]

## Loudness by destination, read 2026-12-14

Each line is the owner of the number, read from its own page today.

- Broadcast programme (EBU R 128, 2023 edition, V5, recommends h to
  m): programme loudness -23.0 LUFS. Verbatim h: "Where attaining the
  Target Level is not achievable practically (for example, live
  programmes), a tolerance of ±1.0 LU is permitted." Verbatim i: "for
  the implementation of Loudness workflows (for example, in Quality
  Control environments) a tolerance of ±0.2 LU is allowed in order to
  take account of measurement errors". The ±0.5 LU of the history
  table ("V3; Target level (−23 LUFS) tolerance changed to ± 0.5 LU
  (except Live-programmes)", June 2014) is not in the V5 text of h;
  use it only if the broadcaster's own sheet states it. True peak:
  verbatim m: "shall not exceed −1 dBTP ... The measurement tolerance
  is ±0.3 dB". A lower target on purpose must be flagged. [S40203]
  Worked case: with R 128 alone, QC passes a pre-recorded file from
  -23.2 to -22.8 LUFS; a spot at -22.6 is 0.4 LU off and fails: apply
  -0.4 dB. Under a sheet that states ±0.5 LU, -22.6 passes.
- Meter settings (verbatim, Tech 3341 2.10): "ITU-R BS.1770 does not
  include the LFE channel in the measurement." and "it shall not be
  included in an 'EBU Mode' loudness meter". Measure full-range
  channels only; if a meter counts LFE, the reading is not 'EBU
  Mode'. Meter: ITU-R BS.1770-5 (11/2023, "In force"; BS.1770-4
  superseded) [S40204] [S40205].
- Short form for broadcast (R 128 s1: commercials, promos): same -23.0
  LUFS and -1 dBTP, and the short-term maximum may not pass -18.0 LUFS
  (+5 LU on the relative scale). No loudness-range limit is set,
  because a short spot has too few short-term values. [S12801]
- Vendor tolerances below (Spotify, Netflix, YouTube) are as the
  vendor's page quoted them on 2026-12-14; none is a primary standard
  and each is [unverified] until the live sheet is opened for the job.
- Spotify (audio ads and music): normalises to -14 LUFS by ITU 1770 at
  playback, and asks -14 integrated and -1 dBTP at most; a master
  louder than -14 keeps true peak under -2 dBTP. Softer files are
  lifted only as far as headroom allows, keeping 1 dB spare. Listener
  settings Loud -11, Normal -14, Quiet -19. The web player and third-
  party devices apply no normalisation. [S12802]
- YouTube: the help page the pack cited is gone (rendered 2026-12-14:
  "this page can't be found"). The earlier reading [S16] stands and
  says playback is balanced and a viewer may turn it off. Not
  re-read; find the current page before quoting a figure.
- Netflix branded content (near-field mix): -27 LKFS plus or minus 2
  LU, dialogue-gated, true peak -2 dBTP, measured over the full
  programme by BS.1770-1; 48 kHz 24-bit LPCM, no lossy audio. [S12805]
  It shows that a gate changes the number: -27 dialogue-gated is not
  -27 integrated. Never carry it to a UAE channel.
- TikTok, Instagram, Snapchat: no loudness figure was read; take the
  number from the platform's own specification or call it "not
  confirmed". Never quote a figure from memory.

The R 128 supplements in full (dialogue loudness, radio and streaming
ranges, room level, dialnorm, the -2 dBTP re-encode ceiling) are in
[broadcast loudness documents](broadcast-loudness-documents.md).

A UAE broadcaster or cinema chain writes its own delivery sheet; its
number overrides every line above (see the broadcaster-spec-intake
playbook).

## Choosing

- A spot for a UAE broadcaster that gives no sheet: ask for it; if
  none comes, mix to R 128 s1 (-23 LUFS, -18 short-term, -1 dBTP) and
  state it as an assumption. Do not use the social target.
- Paid social or a website film: -14 LUFS, -1 dBTP, 12 dB speech gap.
  Fits phones in noise; does not fit a lobby TV played at broadcast
  level, where the same file sounds loud beside -23 programmes.
- Spotify audio ad: -14 or the ad sheet's -16 plus or minus 1.5, -2
  dBTP; the stricter of the two for a file used on both.
- One master for both broadcast and social: do not. A -23 file plays
  quietly on a phone; a -14 file fails broadcast quality control.
  Make two masters from the stems; the cost is minutes.
- Dynamic film with long quiet passages: keep range, mix to -16 and
  state it. A -9 request is declined whatever the brief.

## Failure modes

- Ducking so deep that the music vanishes and returns as a pump:
  join windows, lengthen release, or carve the band instead.
- A mix that meets loudness only because the limiter works 6 dB:
  lower the voice level the mix started from.
- Reading the timeline meter and not the export.

Mini-example: voice -15 LUFS, bed unducked -22, ducked -31 (a 16 dB
gap). The spot's music rises at the end to -21 and the short-term
maximum climbs 3 LU; the end swell was lowered 2 dB.
