# Style guide: shorts with animated captions

Example: [`examples/short-story`](../examples/short-story/job.json) — a narrated story short, 9:16 and 16:9 from one job.

## Pipeline

```bash
python scripts/vep.py captions transcribe voice.mp3 -o voice.words.json --language en     # word timestamps
python scripts/vep.py captions fix voice.words.json -o voice.words.json \
       --replace '$1.87.=>One dollar and eighty-seven cents.' --drop 'us.'                # proofread (always)
python scripts/vep.py jumpcut voice.mp3 --words voice.words.json --range 24.4 52.6 -o cuts.json   # tighten pauses
python scripts/vep.py build job.json --qc                                                 # both formats + QC
```
The captions track reads the words file and the cut list (`"keep": "cuts.json"`), so captions stay in sync
after the jump cuts; music ducking can follow the same words (`duck.words`).

## Presets

| Preset | Look | Use |
|---|---|---|
| `tiktok-bold` | 1–3 words per hit, UPPERCASE Poppins ExtraBold, thick outline + shadow, pop-in (70 % → 114 % → 108 %), active word in yellow, keywords (`emphasis`) in green | TikTok / Reels / Shorts, energetic |
| `clean-minimal` | sentence case, medium weight, thin translucent outline + soft shadow, up to 2 lines, words appear dimmed and light up as spoken | interviews, tutorials, premium brands |
| `karaoke` | one line of up to ~6 words, colour sweep word by word (`\kf`) | music, lyrics, read-along |
| `documental` | classic subtitles on a translucent box, phrase by phrase, slow fades | documentaries, long form, accessibility |

Options per track (`options`): `size_v`/`size_h` (fraction of the width on 9:16 / height on 16:9), `y_v`/`y_h`,
`color`, `active`, `emph`, `words`, `chars`, `font`. Emoji: `"emoji": true` appends a monochrome Noto Emoji
glyph for mapped keywords (`emojiMap`) — libass does not draw colour emoji; use sparingly.

## Layout rules (enforced by the presets)

| | 9:16 (1080×1920) | 16:9 (1920×1080) |
|---|---|---|
| Size | ~127 px font (`tiktok-bold`), ~84 px (`clean-minimal`) | ~106 px / ~80 px |
| Vertical position | centre at 0.585 H (above the bottom UI zone, below faces), clamped inside the safe zone | 0.80–0.88 H (title safe) |
| Horizontal | centred on the frame; width limited symmetrically (right rail of buttons) | centred, ≤ 90 % of the title-safe width |
| Lines | shrink up to 12 % before breaking; then 2 balanced lines | same |

## Short-form editing rules

- Frame 1 already interesting: start on the hook (first line of the story, a result, a question). No logo intro.
- Captions from 0 s; pattern interrupt every 2–4 s (new B-roll, punch-in, emphasis word).
- Remove dead air (`jumpcut.py`); keep 0.10–0.20 s pauses so sentences breathe.
- Music ducked 10–14 dB under the voice; −14 LUFS / −1 dBTP final (automatic).
- Progress bar (`style: "progress"`, `only: "9x16"`) and an end card that loops back visually.
- 16:9 version of a short: same style and timing; B-roll swapped for horizontal clips with `byFormat`.

## For VEGAS / other NLEs

- `captions.py overlay words.json -o caps.mov --size 1080x1920 --fps 30` → transparent ProRes 4444 to drop on a
  track (`alpha: straight`), or `-o frames/%05d.png` for a PNG sequence with alpha.
- `captions.py srt words.json -o captions.srt` for platform subtitles (upload as a separate file too).
- `vegas_prep.py` does the overlay automatically for captions tracks.
