# Professional techniques (how-to with the job format)

Each technique: when to use it, the numbers, and the job keys. Templates that combine them: `templates/`.

## Talking heads

- **Jump cuts / silence removal**: `python scripts/jumpcut.py talk.mp4 --words talk.words.json -o cuts.json --tracks tracks.json`.
  With a transcript it cuts on word boundaries (better than `silencedetect`, which also cuts breaths). Defaults:
  pauses ≥ 0.35 s cut, 0.12 s handle before / 0.12 s after speech, pauses < 0.15 s never cut, pieces < 0.25 s dropped.
  The cut list keeps captions (`keep`) and ducking (`duck.keep`) in sync.
- **Punch-in** on alternate cuts hides jumps: `punch: 1.12` (110–120 %), around the face (`focus` ≈ eyes, upper third).
  Punch to 1.25–1.3 on a key sentence for emphasis; return wide on the next cut. On a 1080p source keep ≤ 1.3.
- **B-roll coverage**: cover every cut you can't hide and every long sentence (> 6–8 s) with B-roll that shows what is
  said; voice continues underneath (L-cut). B-roll shots 1.5–3 s; cut back to the face for emotion/claims.
- **J/L cuts**: start the next line 0.3–1 s under the previous picture (J), or keep the voice over the cutaway (L):
  separate audio and video events with different start/lengths (`examples/jumpcut-talk`).
- **Voice clean-up**: audio track `voice: "light" | "normal" | "strong"` (high-pass 80–90 Hz, FFT denoise, de-esser,
  3:1–4:1 compressor, presence +1.5–2 dB). RNNoise for heavy noise: `denoise: "arnndn:model.rnnn"` (model files from
  the GregorR/rnnoise-models project; check its licence before shipping one). Denoise lightly: artefacts are worse than hiss.

## Reframing to vertical

`focus` keyframes (by hand, or `python scripts/reframe.py clip.mp4 --start S --length L --aspect 9:16`, which follows
motion/detail with a dead zone like a camera operator), `punch`, `box` windows, native vertical B-roll via `byFormat`.
Rules and the order of preference: `vertical.md`.

## Graphics

| Element | Use | Job |
|---|---|---|
| Hook | first 0–2 s of a short, ≤ 6 words, highlight one word | titles `style: "hook"`, `highlight` |
| Lower third | name/role or step; 3–5 s; once per person/step | titles `style: "lower-third"` (on 16:9 bottom-left at 0.72 H — move to `y` 0.55–0.6 when captions are burned in; on 9:16 top of the safe zone) |
| Chapter label | section change in tutorials/long videos | titles `style: "chapter"` (+ `markers` → MP4 chapters) |
| Progress bar | shorts/reels retention cue | titles `style: "progress"`, usually `only: "9x16"` |
| End card / CTA | last 2.5–4 s; one action | titles `style: "end-card"`, `plate: true`, over a blurred/darkened shot (`ffmpegFx: "gblur=sigma=18,colorchannelmixer=rr=0.55:gg=0.55:bb=0.6"`) |
| Intro | ≤ 2 s on YouTube long-form, none on shorts (start on the hook) | — |
| Outro | 5–20 s with end screens on YouTube (keep the bottom-right 25 % clear) | — |
| Captions | always on shorts (sound-off viewers) | captions track, `styles-shorts.md` |

All graphics share one font family (bundled Poppins), one accent colour, one animation language.

## Picture fixes

- **Stabilisation**: `stabilize: true` (vid.stab two pass, `optzoom` crops the borders). Handheld walk-and-talk:
  `{"smoothing": 20}`; tripod micro-shake: `{"smoothing": 8}`. Stabilise before punching in.
- **Speed**: `rate` for constant speed-ups of screen recordings (2–4×, with a visible cue), `speedRamp` for dynamic
  ramps (`cinematic.md`).
- **Colour**: `color.md`; looks: `cinematic.md`; never grade screen recordings.

## Music editing

- Beat grid: `beats.py`; cut 1–2 frames before the beat; sections change on downbeats.
- Duck under speech: `duck: {"under": "VOICE", "db": -12}` or from the transcript (`words`, follows pauses precisely).
- SFX accents sparingly: `sfx` events (`whoosh` on whips, `hit` on the first downbeat, `riser` before a reveal).

## Templates (`templates/`, use with `"extends"`)

| Template | Formats | What it sets |
|---|---|---|
| `short-social.json` | 9x16 + 16x9 | 30 fps, tiktok-bold captions track, hook + progress bar, music ducked, `film` look light |
| `product-promo.json` | 16x9 + 9x16 | 30 fps, `clean` look, step lower thirds, CTA end card, SFX track |
| `tutorial.json` | 16x9 + 9x16 | 30/60 fps, chapters, lower thirds, clean-minimal captions, `voice` chain, no look |
| `cinematic.json` | 16x9 + 9x16 | 24 fps, `cinematic` look (2.39 on 16:9), cinematic title, SFX track |
| `vlog.json` | 16x9 + 9x16 | 30 fps, jump-cut friendly (punch-ins), clean-minimal captions, `film` look, voice chain |
Each template documents its placeholders in comments; the media paths stay in the job that extends it.
