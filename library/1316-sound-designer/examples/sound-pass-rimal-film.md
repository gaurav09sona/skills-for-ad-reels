# Sound pass (`sound-pass`)

- Client: Rimal Roastery (fictional)
- Version: v1, 2027-02-16
- Author: `sound-designer`
- Status: draft
- Built from: `rough-cut` v1 (signed off); `generation-plan` v1 (signed
  off, voice, effects and music assets accepted); `creative-brief` v1;
  `brand-guidelines` v1; `arabic-brand-sheet` v1 (signed off)

## Voice

Piece c0142, the 22-second roast film; destination D1 speaks Arabic.
Register from the brand sheet: white dialect, no Gulf line.

- V1. Line L1: "من حبة خضراء إلى فنجانك" (min habba khadra' ila fenjanik;
  from a green bean to your cup). White dialect. Voice
  `voice-rimal-ar-01`, designed in the library tool, no clone. Model
  `eleven_v4`; stability 0.6, similarity 0.75, style 0, speed 1.0; seed
  4410. Asset A-v1. Start frame 12 (0.40 s), end 87 (2.90 s). Transcript
  check: equal to the script. Right: generated voice on a paid plan,
  text owned by the client, no real person's voice; proof in the
  generation-plan row. `arabic-editor`: agree, 2027-02-18.
- V2. Line L2: "نحمّصها صباح اليوم، وتصلك خلال خمسة أيام" (nuhammisuha
  sabah al-yawm, wa tasiluk khilal khamsat ayyam; we roast it this
  morning, and it reaches you within five days). White dialect; same
  voice, model and settings; seed 4410. Asset A-v2. Start frame 240
  (8.00 s), end 366 (12.20 s). Transcript check: equal (the number is
  written in words in the script). Right: as V1. `arabic-editor`:
  agree, 2027-02-18.
- V3. Line L3: "جرّب أول كيس" (jarrib awwal kis; try your first bag).
  Same voice and settings; seed 4410; previous text L2 sent. Asset
  A-v3. Start frame 558 (18.60 s), end 612 (20.40 s). Transcript
  check: equal. Right: as V1. `arabic-editor`: agree, 2027-02-18.

The English hero cut (D2) plays muted by design with captions: Not
applicable: no English voice is made for D2.

## Effects

Count of accents: 4. Smallest gap between two accents: 3.2 s.

- E1. Event: first crack in the roaster drum (shot 3). Frame 150.
  Source generated, `eleven_text_to_sound_v3`, prompt "coffee beans
  cracking in a roasting drum, close, dry", 2.0 s. Layer body. Level
  -12 dB against the voice. Asset A-e1. Right: generated, paid plan.
- E2. Event: beans poured into the cooling tray (shot 5). Frame 330.
  Source generated, v3, "green-roasted coffee beans poured into a metal
  tray, close, dry", 1.4 s. Layer transient and tail. Level -12 dB.
  Asset A-e2. Right: as E1.
- E3. Event: cup set on its saucer (shot 9, the reveal). Frame 473.
  Source generated, v3, "ceramic cup set on a saucer, one contact,
  dry", 0.8 s; the hit starts 1 frame early (frame 472). Level -10 dB.
  Asset A-e3. Right: as E1.
- E4. Event: the price line appears (title T3). Frame 570. Source
  engine cue `tick`, seed 7, 5 frames, `gainDb` -20. Layer transient.
  Right: made in code, no outside right.
- B1. Bed: roastery room tone under all shots, generated "large
  roastery room tone, distant fan, no music, no voices", 30 s looped
  with a 2 s crossfade; level -26 dB against the voice; crossfade at
  each cut of place: 12 frames. Asset A-b1. Right: as E1.

## Music

Asset A-m1. Source generated, `music_v2_5`, instrumental
(`force_instrumental`), prompt "warm acoustic guitar and soft hand
percussion, unhurried, 96 bpm, short build then a clean ending", 23.5
s. Tempo measured 96.4 bpm by the edit suite's beat grid, confidence
7.1 (a clear grid); first beat frame 4; beat frames from the exact time.
Cuts on a beat within 2 frames: five of six (frames 98, 192, 286, 379,
567). Cut off the beat: the reveal cut at frame 471, 2 frames before
the beat at 473; kept because the pour ends on 470 (the editor's
reason). Start frame 0. Tail 1.2 s, fade 30 frames. Level -17 dB
against the voice in speech, -7 dB between lines. Right: Eleven Music,
Scale plan held by the client's account; the terms' eligibility row for
that plan reads "fewer than 10 employees" and Rimal has nine staff;
media rights cover online commercial use (Reels, landing page), not
film, TV or radio. Terms read 2026-12-06, last updated 2026-10-09.
Proof: LIC-music-a-2027.

## Mix

- Frame rate 30; length 22.0 s (660 frames).
- Platform and placement: Instagram Reels vertical short (D1).
- Target: about -14 LUFS integrated, -1 dBTP; source: no written
  specification; assumption recorded.
- Measured on the export: integrated -14.2 LUFS; short-term maximum
  -11.9 LUFS (the final swell, lowered 2 dB); true peak -1.3 dBTP.
- Voice gap over music in speech: 15.8 dB (target 12 or more).
- Duck: 8 dB, engine gain curve, windows joined under 0.6 s; low cut
  150 Hz in speech.
- Limiter reduction at the loudest peak: 2.1 dB.
- Mono fold difference: -0.9 LU (limit 3).
- Transcript check of the whole mix: equal to the script.
- Muted check: from the captions and frames the message reads "one
  batch, roasted today, try the first bag", equal to the story sentence.
- notHeard: the voice on a phone speaker and in earphones; the Arabic reading
  beyond Gemini's transcript and the attested-usage sheet; the cup contact E3 on
  a phone; the music against the brief. Not heard by anyone at this version.

## Stems

Reference is the store place under c0142/snd/. Names follow the creative
file pattern.

- voice: `rim_c0142_snd_voice_ar_v1.wav`; 22.0 s; peak -7.4 dBFS;
  -15.1 LUFS; common to language versions: no.
- music: `rim_c0142_snd_music_v1.wav`; 22.0 s; peak -8.0 dBFS; -21.6
  LUFS; common: yes.
- effects: `rim_c0142_snd_fx_v1.wav`; 22.0 s; peak -9.1 dBFS; -30.4
  LUFS; common: yes.
- bed: `rim_c0142_snd_bed_v1.wav`; 22.0 s; peak -14.2 dBFS; -38.0 LUFS;
  common: yes.
- mixdown: `rim_c0142_snd_mix_ar_v1.wav`; 22.0 s; peak -1.3 dBFS; -14.2
  LUFS; common: no.

## Open items

| Item | Owner | Due |
|---|---|---|
| Listen on a phone and in earphones | Layla, founder | 2027-02-17 |
| Voice test on L1 to L3: transcript, rating | `sound-designer` | 2027-02-17 |
| Reveal cut sits 2 frames early | `film-editor` | 2027-02-17 |

## Hand-off

| To | What they do next | By |
|---|---|---|
| `film-editor` | Place mixdown, keep E3 at 472 | 2027-02-17 |
| `quality-reviewer` | Read back against notHeard | 2027-02-17 |
