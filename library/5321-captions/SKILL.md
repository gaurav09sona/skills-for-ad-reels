---
name: captions
description: Make captions and subtitles for any video, in English, Hindi and other languages - word-level transcription (local Whisper), caption pages, SRT/VTT/ASS files, and burned-in animated styles (word-pop, karaoke, clean, boxed) that work on any FFmpeg build. Use for shorts captions, accessibility subtitles, lyric/karaoke text, fixing brand-name spellings from a script, or caption data for HyperFrames/Remotion components.
---

# Captions

Three local scripts, run in order. Nothing leaves the machine.

```
audio/video ──transcribe.py──▶ words.json ──captions.py──▶ *.pages.json + .srt + .vtt + .ass
                                                   │
                              video + pages.json ──burn.py──▶ captioned.mp4
```

Scripts live in `scripts/` next to this file. Python deps install themselves through `uv run` (PEP 723 headers); `captions.py` is standard library only.

## 1. Transcribe

```bash
uv run scripts/transcribe.py vo.wav -o words.json --lang en --prompt "Sumora, HyperFrames"
uv run scripts/transcribe.py vo.wav -o words.json --script script.txt   # known script: exact spelling + punctuation
```

- Transcribe the **voice-over stem**, not the final mix: music lowers accuracy.
- When a script exists (TTS voice-over, read script), always pass `--script`. Whisper keeps the timing and the script supplies the words, so brand names and punctuation come out exactly right.
- Models: `base.en` is fast for English, `small` (default) for mixed or accented speech, `large-v3` for hard audio. Non-English without `--script` defaults to `medium`. The first run downloads the model.
- The script prints how many words are low-confidence. Check those, especially names and numbers.

## 2. Make pages and subtitle files

```bash
python3 scripts/captions.py words.json --preset short     # 1-3 words, uppercase  (Reels/TikTok/Shorts)
python3 scripts/captions.py words.json --preset karaoke   # 4-6 words, 2 lines     (lyrics, explainers)
python3 scripts/captions.py words.json --preset long --size 1920x1080   # 2 x 42 chars (YouTube, accessibility)
```

Writes `<name>.pages.json` (used by `burn.py`, HyperFrames and Remotion), `.srt` and `.vtt` (platform uploads, players), and `.ass` (karaoke timing for libass players). Any preset value can be overridden, e.g. `--max-words 2 --upper no`.

## 3. Burn in

```bash
uv run scripts/burn.py video.mp4 words.pages.json --style pop --font assets/brand/Font-Bold.ttf --highlight "#FFE600"
```

| Style | Looks like | Use for |
|---|---|---|
| `pop` | 1-3 big words, heavy outline, active word coloured and lifted | shorts, hooks, UGC ads |
| `karaoke` | full phrase, spoken words bright, upcoming dim, active coloured | music videos, explainers |
| `clean` | sentence case, thin outline, soft shadow | longform over calm footage |
| `boxed` | lines on a rounded translucent box | busy or bright footage, talking heads |

Default position: 68% down for vertical video (inside the 9:16 safe zone), 86% for wide. Move with `--y 0.75`. Use the brand font and brand highlight colour.

## Hindi and other languages

```bash
uv run scripts/transcribe.py vo.wav -o words.json --lang hi --script vo.txt   # vo.txt in Devanagari
python3 scripts/captions.py words.json --preset short
uv run scripts/burn.py video.mp4 words.pages.json --style pop
```

- **Always pass `--script` for Hindi.** Whisper's timings are good, its Hindi spelling is not (अपके for आपके, डोग for डॉक); with the script every word is right. Write the script in the writing system you want on screen: Devanagari for Hindi captions, Latin letters for Hinglish.
- **Burning in** picks a Devanagari font by itself (Kohinoor Devanagari on macOS, Noto Sans Devanagari on Linux from `fonts-noto-core`, Nirmala UI on Windows), or use `--font` with a brand font that covers Devanagari.
- **Shaping:** Devanagari vowel signs and conjuncts (बि, र्थ, ट्स) need text shaping. `burn.py` uses Pillow's raqm, which needs fribidi: `brew install fribidi` (macOS) or `sudo apt install libfribidi0` (Linux). Without it `burn.py` stops rather than burning broken text. SRT/VTT files and captions inside HyperFrames (Chrome) need nothing extra.
- Hindi words are short, so a `pop` page of 3 words passes quickly; try `--max-words 2` and check the reading speed.
- Other complex scripts (Arabic, Bengali, Tamil, Thai, ...) get the same shaping check; pass `--font` with a font for that script.

## Choosing an output

| Need | Deliver |
|---|---|
| Shorts / Reels / TikTok | burned-in `pop` or `karaoke`; also upload `.srt` where the platform accepts it |
| YouTube longform | upload `.srt` / `.vtt` (searchable, toggleable); burn in only for social cut-downs |
| Captions animated inside a HyperFrames or Remotion composition | feed `*.pages.json` to the engine's caption component (`hyperframes:hyperframes` captions, `remotion:remotion-captions`) instead of burning |
| Accessibility | `long` preset, sentence case, max 2 lines, min 1 s on screen |

## Rules

- Captions are on screen from the first spoken word. Hooks stay readable without sound.
- Never cover the product, a face or UI the viewer must read. Move with `--y`.
- Reading speed: at most about 3 words a second for pop, 17 characters a second for long.
- Check three frames (start, middle, end) of the burned video before delivering.
- See `references/styles.md` for type, colour and timing guidance.
