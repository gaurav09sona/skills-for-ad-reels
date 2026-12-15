# Motion-Barel sound library

Three sources, none of them dependent on another skill.

## 1. Original music by Arthur Barel (`assets/music/`)

Composed, arranged and orchestrated by Arthur Barel, the author of the skill, and rendered with an AI tool from his melodies. It is his work, shipped with the skill under the Creative Commons Attribution 4.0 license (CC BY 4.0): free to use, including commercially, with the credit "Original music: composition, arrangement and orchestration by Arthur Barel". Never credit the music to the rendering tool.

**Format**: 34 tracks as 68 kbit/s stereo Opus (about 30 MB), all instrumental, between -15 and -18 LUFS, each with a real ending; plus 14 short cuts in `short/` (about 2.4 MB). Most themes come in two variants, `_a` and `_b`: listen to both and keep the one that serves the film best. File names: `NN_title_<tempo>bpm_<length>_<variant>.opus`.

Each track ships with a **cue sheet**, produced by `scripts/calage_musique.py` (the script writes `<name>.calage.json` and `<name>.calage.md`; in this edition the Markdown sheet is shipped as `<name>.cues.md`, next to `<name>.calage.json`): tempo and how confident the measurement is, beat and bar grid, sections, peak moment, ending, loudness, edit points for shortening. In the JSON, the `role` and `confiance_tempo` values stay in French because the script writes them (`temps fort` = high-energy, `corps` = body, `cassure` = break, `fin` = ending; `élevée`, `moyenne`, `faible` = high, medium, low); the `.cues.md` sheets show them in English.

| No. | Role | Files | Length | Suggested use |
|---|---|---|---|---|
| 01 | Institutional, serious | `01_dignified-resolve_…_a`, `01_institutional-resolve_…_a` | 2 min | Institutions, banks, public bodies: dignified and steady |
| 02 | Corporate, pride | `02_proud-groove_…_full`, `02_proud-groove_…_b`, `02_pride-ad_…_a/_b` | 2 min 47 / 2 min | Corporate ad, prestige. Proud Groove (Afro-orchestral: djembe, talking drum, kora, balafon, string quartet): intro 0 to 19 s, groove from 19 s |
| 03 | Tech, software | `03_tech-ad_…_a/_b` | 2 min | Software, app, innovation |
| 04 | Social media | `04_social-media_…_a` (1 min 17), `_b` (2 min) | 1 min 17 / 2 min | Short, energetic, vertical formats |
| 05 | Neutral bed for voice | `05_neutral-voice-bed_…_a/_b` | 2 min | Tutorial, presentation, dense voice-over: under the voice |
| 06 | Emotion, memory | `06_emotion-heritage_…_a/_b` | 2 min | Tribute, heritage, a moved institution |
| 07 | Trailer | `07_trailer_…_a/_b` | 2 min (55 s in `short/`) | Teaser, event launch |
| 08 | News opener | `08_news-opener_…_a` (42 s), `_b` (2 min) | 42 s / 2 min (31 s in `short/`) | Newscast opener, news flash |
| 09 | Magazine opener | `09_magazine-opener_…_a/_b` | 2 min (31 s in `short/`) | Talk show, culture magazine |
| 10 | Sonic logo | `10_sonic-logo_…_a/_b` | 10 s | Audio logo, end of a spot |
| 11 | Radio ident | `11_radio-ident_…_a/_b` | 2 min (13 s in `short/`) | Station imaging, liner |
| 12 | Transitions | `12_transition-balafon-shaker_…`, `12_transition-impact_…`, `12_transition-riser_…` (a and b) | 22 to 52 s (3 to 4 s in `short/`) | Between shots, reveal, impact |
| 13 | Action and sports | `13_action-sports_…_a/_b` | 2 min 09 / 1 min 57 | Sports, outdoors, adventure |
| 14 | B2B, finance | `14_b2b-finance_…_a/_b` | 2 min 38 / 2 min 35 | Business to business, finance, development |

**Tempo: confirm by ear.** The tempo in the file name comes from a first measurement. The cue sheet gives the current measurement and its confidence: on these percussion-heavy tracks it is often low, and the reading can land on another pulse (half, double, or in a 3:2 or 4:3 ratio: for example 106 read for 71). Before cutting on the beat, listen, then regenerate the sheet with the right tempo: `python -I scripts/calage_musique.py <track> --bpm <tempo>`.

**Pick a track**: by project type and tone (table above), then by length. **Sync**: put the cue sheet's peak moment on the reveal (logo); land major cuts on the downbeat of a bar; shorten by cutting from an edit point in the cue sheet to the real ending of the track (no abrupt fade), or take the cut in `short/`, edited on bar starts with its real ending. **Copy** the chosen file into the project's `assets/` folder (an absolute path fails at render time with no error message). **Credit**: the line above, in the video description or in the end credits.

## 2. Code-synthesized sounds (free, cleared for publication)

- `scripts/fond_sonore.py` (music bed): a fallback music bed (112 BPM, A minor) and sound effects (whoosh, pop, click, chime, beep) timed to the start of each voice phrase, ducked under the voice, premixed.
- `scripts/warm_sfx.py` (from saas-motion-kit, MIT): 6 soft UI sound effects (pop, tick, confirm, reveal, whoosh-soft, error-soft).

## 3. Your own SFX library (optional)

- **Location**: write the folder path in `profile/README.md` (a folder of audio files or ZIP archives).
- **Catalog**: `python -I scripts/catalogue_sons.py "<library folder>" profile/sfx-catalog` writes `profile/sfx-catalog.json` and `.md` (collection, file, duration, peak, peak time, family, suggested use). Nothing is extracted or modified.
- **Extraction**: `python -I scripts/extrait_son.py profile/sfx-catalog.json "<sound name>" <project>/assets/sfx` copies only the chosen sound into the project, as a 48 kHz WAV.
- **License**: your sounds keep their own license. They are never copied into the skill or redistributed with it.

## 4. Mixing rules (reminder)

Music about 9 dB below the voice at rest, ducked a further 10 dB while someone is speaking (the bed's integrated loudness is about 12 dB under the voice's, an average that includes the ducking); sound effects lowered by 8 dB during speech; master at -16 LUFS (web) or -23 LUFS (TV). Details: `sound-voice-music.md`.
