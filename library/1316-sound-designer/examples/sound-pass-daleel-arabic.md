# Sound pass (`sound-pass`)

- Client: Daleel Home Care (fictional)
- Version: v2, 2027-05-11
- Author: `sound-designer`
- Status: draft
- Built from: `rough-cut` v1 (signed off); `generation-plan` v1 (signed
  off, voice and effects assets accepted); `creative-brief` v1;
  `brand-guidelines` v1; `arabic-brand-sheet` v2 (signed off)

## Voice

Piece c0207, a 15-second air-conditioning spot for Abu Dhabi and Al Ain
households; destination Instagram Reels and Stories, Arabic. Register
from the brand sheet: white dialect with one Gulf greeting, confirmed
by the client's own reader (Mariam, dispatcher).

- V1. Line L1: "هلا والله… المكيّف ما يبرّد؟" (hala wallah, al-mukayyif
  ma yebarrid; welcome... is the air conditioner not cooling?). Gulf
  greeting then a Gulf question. Voice `voice-daleel-ar-02`, designed
  from a Gulf-speech sample, no clone. Model `eleven_v4`; stability
  0.6, similarity 0.75, style 0, speed 1.0; seed 7711. Asset A-v1.
  Start frame 15 (0.50 s), end 90 (3.00 s). Transcript check: equal.
  Right: generated voice on a paid plan, text owned by the client, no
  real person's voice. `arabic-editor`: agree, 2027-05-10.
- V2. Line L2: "ستون فنّياً في خدمتك في أبوظبي والعين" (sittun fanniyan
  fi khidmatik fi Abu Dhabi wal-Ain; sixty technicians at your service
  in Abu Dhabi and Al Ain). White dialect. Same voice and settings;
  seed 7711; previous text L1 sent. Asset A-v2 (second take: the first
  read "60" as English digits; the script now writes the number in
  words and the take was remade). Start frame 150 (5.00 s), end 255
  (8.50 s). Transcript check: equal after the remake. Right: as V1.
  `arabic-editor`: agree, 2027-05-10.
- V3. Line L3: "دليل للصيانة المنزلية. اتصل الآن" (Daleel lis-siyana
  al-manziliyya, ittasil al-an; Daleel Home Care, call now). White
  dialect. Same voice and settings; seed 7711. The brand name "دليل" is
  in the pronunciation dictionary with its Arabic spelling, checked
  alone before the line. Asset A-v3. Start frame 345 (11.50 s), end 420
  (14.00 s). Transcript check: equal. Right: as V1. `arabic-editor`:
  agree, 2027-05-10.

## Effects

Count of accents: 3. Smallest gap between two accents: 4.9 s.

- E1. Event: the compressor of the air conditioner stops (shot 1).
  Frame 40. Source generated, `eleven_text_to_sound_v3`, prompt "air
  conditioner compressor rattles and shuts off in a quiet living room,
  dry", 1.8 s. Layer body and tail. Level -12 dB against the voice.
  Asset A-e1. Right: generated, paid plan.
- E2. Event: cool air from the vent after the repair (shot 5). Frame
  190. Source generated, v3, "soft steady airflow from a ceiling vent,
  dry, no music", 2.0 s. Layer bed swell. Level -16 dB. Asset A-e2.
  Right: as E1.
- E3. Event: the end card appears (title T2). Frame 340. Source engine
  cue `pop`, seed 7, 8 frames, `gainDb` -12. Right: made in code.
- B1. Bed: villa living room tone, generated "quiet villa living room
  room tone, faint traffic outside, no music, no voices", 20 s; level
  -24 dB against the voice; crossfade at the cut of place: 12 frames.
  Asset A-b1. Right: as E1.

## Music

Not applicable: the spot carries its mood on room tone and the voice. A
track would compete with a Gulf voice that must be clear at low volume
on a phone; the brand sheet also asks for a plain register. A music
bed was offered in the generation plan and dropped by the Director.

## Mix

- Frame rate 30; length 15.0 s (450 frames).
- Platform and placement: Instagram Reels and Stories, vertical.
- Target: about -14 LUFS integrated, -1 dBTP; source: no written
  specification; assumption recorded.
- Measured on the export: integrated -14.4 LUFS; short-term maximum
  -12.6 LUFS; true peak -1.6 dBTP.
- Voice gap over music in speech: Not applicable: no music. Voice over
  the bed: 24.9 dB; over the effects: 8.3 dB.
- Duck: Not applicable: no music; the bed is lowered 3 dB inside the
  speech windows by hand.
- Limiter reduction at the loudest peak: 1.4 dB.
- Mono fold difference: -0.4 LU (limit 3).
- Transcript check of the whole mix: equal to the script.
- Muted check: from the captions and frames the message reads "the
  air conditioner stopped; sixty technicians; call Daleel", equal to
  the story sentence.
- notHeard: any person hearing the Gulf accent of V1 and V2 (Gemini's transcript
  and accent rating stand in); the voice on a phone speaker at low volume; E1's
  rattle in earphones. Not heard by anyone at this version.

## Stems

Reference is the store place under c0207/snd/.

- voice: `dal_c0207_snd_voice_ar_v2.wav`; 15.0 s; peak -6.8 dBFS; -14.9
  LUFS; common to language versions: no.
- music: Not applicable: no music.
- effects: `dal_c0207_snd_fx_v2.wav`; 15.0 s; peak -10.2 dBFS; -31.6
  LUFS; common: yes.
- bed: `dal_c0207_snd_bed_v2.wav`; 15.0 s; peak -15.0 dBFS; -39.8 LUFS;
  common: yes.
- mixdown: `dal_c0207_snd_mix_ar_v2.wav`; 15.0 s; peak -1.6 dBFS; -14.4
  LUFS; common: no.

## Open items

| Item | Owner | Due |
|---|---|---|
| Voice test on V1 and V2: transcript, rating | `sound-designer` | 2027-05-12 |
| Listen on a phone at low volume | Khalid, owner | 2027-05-12 |

## Hand-off

| To | What they do next | By |
|---|---|---|
| `film-editor` | Place mixdown; E3 stays at 340 | 2027-05-12 |
| `quality-reviewer` | Read back against notHeard | 2027-05-12 |
