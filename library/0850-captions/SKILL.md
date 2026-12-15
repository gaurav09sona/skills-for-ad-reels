---
name: captions
description: Make word-synced captions for a short as a SEPARATE green-screen clip (plus optional ProRes 4444 alpha) for After Effects / CapCut - white uppercase text (with optional yellow key words), black outline, hard drop shadow, 2-3 words at a time, centred low on the frame, kept clear of the YouTube Shorts UI, timed to the narration voice. Use when the user asks for captions, subtitles, "caption greenscreen", "teks ikut suara", "captions skill", or invokes /captions for any short.
---

# Captions (green screen, voice-synced, Shorts-safe)

The user edits captions further in After Effects or CapCut, so captions are NEVER burned into the film. Deliver a separate clip on pure green (`#00FF00`), same size, fps and frame count as the film, which they key with Keylight.

## Look (locked Shorts reference)
- Position: centred horizontally; the middle of the capitals at **71.5 % of the frame height** (under the character's chest). The middle of the capitals is the anchor, so a comma or a Q never moves a caption.
- White, UPPERCASE, Arial Black, **3.2 % of frame height** (82 px at 2560). Black outline; **hard** black drop shadow down-right. The shadow is solid on purpose: a blurred/semi-transparent shadow keys into a green-grey fringe.
- **Punctuation is kept** as in the script (`MONA LISA.` / `PARIS,` / `1911.`). `--strip-punct` removes trailing `. , ; :`.
- **2-3 words max** per caption. A caption never crosses a sentence/comma or a pause in the voice, never ends on a glue word (`the`, `of`, `with`, `yang`, `di`, `dengan`, ...), never splits a name (`Mona | Lisa`), and avoids lone single words.
- Each caption appears on the frame its first word is spoken (a 5-frame pop `0.85 -> 1.06 -> 1`) and holds until the next one. After a pause in the voice it leaves `0.25 s` after its last word.

## YouTube Shorts safe zone (must hold for every caption, at the pop's 1.06 peak)
Conservative overlay areas:
- action buttons: right 16 % of the width
- title/channel/music: bottom 25 % of the height
- top bar: top 8 % of the height

The script measures every caption's ink, prints `WARNING outside the Shorts safe zone: <text>` for any that cross a zone, and prints the reach (should be about `83.8 % of width, 69.8-74.0 % of height`). Chunks are split so they fit `--max-width 0.68`. A single long word is shrunk to fit. Never deliver with a `WARNING`: lower `--size`, or raise `--y` a little.

## Subagent & Model Routing in Antigravity
- Routine caption rendering & safe-zone checks: run directly or via an `invoke_subagent` worker with `Model: "flash"` (the script prints timing, splitting and safe-zone metrics deterministically).
- Visual inspection: use `read_file` on extracted frames / contact sheets to confirm readability and zero green fringe.
- Use `inherit` or `pro` only when modifying `scripts/captions.py` logic or designing a new caption style.

## Steps
1. **Locate this skill's bundled scripts**:
   Look for `scripts/captions.py` and `scripts/words_from_voice.py` inside this `captions` skill directory (or `scripts/` in the active video project).
2. **Word timings**: locate the short's `words.json` (e.g. `stories/<slug>/voice/words.json`). If missing, build it first from `voice.wav` + `SCRIPT.md` using `faster-whisper`:
   ```bash
   python <skill>/scripts/words_from_voice.py <voice.wav> <SCRIPT.md> <words.json> [en|id]
   ```
   The times must match the film's audio (the final's voice starts at `0 s`).
3. **Test span first** (let the user inspect a short test before a full render):
   ```bash
   python <skill>/scripts/captions.py stories/<slug>/voice/words.json out/<slug>/captions --start 0 --dur 10 \
     --preview "out/<slug>/final/<Title>.mp4" --alpha
   ```
   It prints every caption with its times and the safe-zone check, and writes:
   - `captions_green.mp4`
   - `captions_alpha.mov`
   - `captions.json`
   - `captions_preview.mp4` (film + keyed captions + sound, for checking only)
4. **Check**:
   - Pull frames of the widest captions from the preview with the Shorts zones drawn in red (`ffmpeg` `drawbox`: `x=iw*0.84` from `y=ih*0.45`, `y=ih*0.75` to the bottom, and top `ih*0.08`), `hstack` them into one sheet, and inspect it directly with `read_file`.
   - Inspect one full-res crop via `read_file` for green fringe.
   - Present clickable `[captions_preview.mp4](file:///...)`, `[captions_green.mp4](file:///...)`, and the printed caption list to the user.
5. **Full render**: after the user confirms, render full length with `--dur <film frames / fps>` (and `--fps 60` for 60 fps finals) so the clip has exactly the film's frame count (verify with `ffprobe -count_packets`).

## Knobs (`scripts/captions.py`)
- `--y 0.715`: vertical centre position (fraction of frame height)
- `--size 0.032`: font size (fraction of frame height)
- `--max-width 0.68`: widest caption (fraction of frame width)
- `--font <ttf>`: custom TTF/OTF font path (defaults to Arial Black / DejaVu Sans Bold)
- `--max-words 3`: maximum words per caption chunk
- `--gap 0.30`: voice pause duration (seconds) that breaks a phrase
- `--hold 0.25`: seconds a caption stays after its last word on a pause
- `--lead 0`: frames early
- `--no-pop`: disable 5-frame pop scale animation
- `--lower`: keep original casing instead of uppercasing
- `--strip-punct`: remove trailing `. , ; :`
- `--key-color FFD21F`: render emphasized KEY WORDS (ALL CAPS words in `words.json`, or `"key": true`) in hex color (e.g. `#FFD21F` yellow), with the rest white
- `--alpha`: also export `captions_alpha.mov` (ProRes 4444 with alpha)
- `--keep "the snail hole"` (repeatable): never split this phrase across captions; a longer chunk is allowed only for a kept phrase and must still fit `--max-width`. Read the full caption list after every full render and fix names or phrases that got split. If a breath just over `0.30 s` splits a phrase, raise `--gap` to `0.35`.

## AE / CapCut notes for the user
- **Green clip:** use Keylight / Chroma Key with Screen Colour = `#00FF00` (pure green). Encoded as `yuv444p` CRF 8 so edges stay sharp.
- **Alpha `.mov`:** needs no key at all (drop it straight on top). With `--key-color`, prefer `--alpha`: green despill can shift yellow toward orange, and `--preview` uses `captions_alpha.mov` automatically when present.
- **`captions.json`:** lists each caption's text, key-word flags, and in/out seconds/frames for rebuilding as native text layers.
