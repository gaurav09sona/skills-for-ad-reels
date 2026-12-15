# Route: edit (ffmpeg and NLE-style work on existing footage)

Use when: the job is cutting, reframing, captioning, mixing or colouring **footage**, or blending footage with motion graphics. ffmpeg is assumed; if absent, say what cannot be done. All commands use argument lists (paths may contain spaces).

## Route contract
**(a) Still and segment.** Still: `ffmpeg -ss T -i in.mp4 -frames:v 1 f.png`. Segment: `ffmpeg -ss A -to B -i in.mp4 ...` (put `-ss` before `-i` for fast seeking). `tools/contact-sheet.mjs` does stills at many times.
**(b) Low-fi full preview.** Assemble the full cut at a small size and high CRF first, to a new path.
**(c) Determinism.** The edit is a command list or a script that can be rerun; keep it in the project, not typed once.
**(d) Assets.** Source clips are read-only. Record each in `assets.md` with source and rights; write outputs to a new folder.
**(e) Source-level checks.** None beyond the file. Use the file-level evidence pack: contact sheet, motion energy, deliver-check, listen-through.

## Encoder note
Pick the H.264 encoder from `ffmpeg -encoders`: `libx264` if present, else `libopenh264` (this is the case on some distributions). Do not hard-code `libx264`; `npx remotion ffmpeg` also carries it. For frame rates, mattes, track edits and grading see [footage](../references/footage.md). Use `-pix_fmt yuv420p` and `-movflags +faststart` for web.

## Recipes (shape only; adapt)
- **Trim:** `-ss A -to B -i in -c:v ENC -c:a aac out` (re-encode for frame accuracy).
- **Concat:** the concat demuxer for identical streams; the concat filter when sizes or rates differ (scale and fps-match first).
- **Speed:** video `setpts=PTS/2`, audio `atempo=2` (chain for beyond 2x).
- **Reframe:** `crop=ih*9/16:ih,scale=1080:1920` for a centre 9:16; keep the subject in the safe area; offset the crop with `x=` if needed.
- **Captions:** burn in with the `subtitles` filter (needs libass) or `drawtext`; keep text inside the safe area and at or under about 20 characters per second.
- **Audio mix and duck:** music under voice with `sidechaincompress` (voice as the key); set depth by ear, then measure.
- **Loudness:** measure with `ebur128`; normalise with `loudnorm` (two pass) to the target in `tools/platforms.json` (unverified).
- **Colour:** match clips with `eq`, `colorbalance` or `curves`; keep limited range and bt709 tags for the web.
- **Banding:** add light noise or `gradfun` before the 8-bit encode; verify on a dark gradient still.
- **Overlay motion graphics:** render the graphics (another route) to a file, then composite with `overlay`; use ProRes 4444 or WebM alpha for transparency.

## Practice
Follow [editing](../references/editing.md): low-fi assembly first, audio first for speech, matched levels, cut on motion, motivated transitions, a declared hold before the payoff.

## Checks
Run `tools/report.mjs` on the finished file. Export once from the source, to a new path, then `tools/deliver-check.mjs` it.
