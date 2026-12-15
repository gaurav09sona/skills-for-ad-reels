# Finish: check, watch, export, report

## Check and render

In the project folder:

```bash
npx hyperframes lint                    # after the first pass and after structural changes
npx hyperframes check --json            # fix every error, weigh every warning
npx hyperframes snapshot --review       # read all three sheets (/hyperframes references/review.md)
npx hyperframes preview --background    # confirm the URL returns 200; give the user the #project/<name> URL
npx hyperframes render --quality delivery -o renders/<slug>-<W>x<H>.mp4
```

Work on stills (`npx hyperframes snapshot --at <seconds>`) and short `--quality draft` renders. Render the delivery file once the film is finished. Confirm the file is not empty and that `ffprobe` reports the root `data-duration`, `data-width` and `data-height`.

## Watch it like a viewer

- If your model understands video and audio (GPT-6.3 Astra does), watch and listen to the whole render as a first-time viewer on a phone: every frame can look right while the whole still feels off. Always make contact sheets too and read every one (other models rely on these alone):
  `ffmpeg -i renders/<file>.mp4 -vf "fps=2,scale=480:-2,tile=5x4" review/contact-%02d.png`
- Around every cut and hero move: `npx hyperframes snapshot --range START,END --frames 8`.
- Frame-rate stutter: in OpenAI's film, Astra caught hands moving at 24 fps inside a 60 fps video. On every fast move, step through each frame (`npx hyperframes snapshot --range START,END --frames <fps x seconds>`) and look for repeated frames. The usual causes are a clip at a lower frame rate than the render, or stepped animation: match the frame rates or retime the move.
- Sound: `npx hyperframes audio renders/<file>.mp4 --json`. The music runs the whole film and ends on a bar under the end card; every effect has a cause on screen and lands on it; the mix sits near -16 to -14 LUFS with true peak at or below -1 dBTP. If you did not hear it, say it was measured, not heard.

Fix defects first: text cut off or outside the safe box; copy unreadable at phone size or on screen shorter than its read time; jumps at cuts, a white flash at a seam (`seam-craft`), stutter, or things that pop on with no move; a logo that is not the site's file, or is distorted or recolored; silence, clipping or sound off the picture; any claim `BRIEF.md` does not support.

Then hold the film against the bar in `SKILL.md`, `examples.md` and the user's films: name every template smell and anything that looks copied, and fix it. Write each note as `t=4.2s · where · problem -> change` (references/review.md), fix, render again and look again, while the budget allows. List what is left in `REVIEW.md`.

## Export for X

HyperFrames renders already write H.264 with 4:2:0 and faststart, so first check each render with `ffprobe`: `h264`, `yuv420p`, sample aspect ratio `1:1`, AAC audio, the requested width and height, and the expected duration. If every check passes, deliver the render as it is; a second encode only loses quality. Re-encode only a file that fails a check, and never scale:

```bash
ffmpeg -i renders/<slug>-<W>x<H>.mp4 -vf setsar=1 -c:v libx264 -profile:v high -pix_fmt yuv420p -crf 18 -preset slow -c:a aac -b:a 128k -ar 48000 -movflags +faststart export/<slug>-<W>x<H>-x.mp4
```

Check that export the same way. Sizes for X: 1080x1350 (feed, the default), 1920x1080, 1080x1080, 1080x1920. Each extra size is its own layout, never a crop or a letterbox of another (`/hyperframes` references/types/vertical.md).

## Report

- The path of each delivered MP4, the project folder and the preview URL.
- One line per shot: `0.0-3.0 s · what the viewer sees`.
- The idea in one line, the runners-up in one line each, and the short form of `REVIEW.md`: what you watched, what you only measured, what is left.
- What you would do with more time, and new reusable moves the user could add to a motion library.

Leave the preview running while the user is still editing; otherwise stop it with `npx hyperframes preview --stop`.

## If something breaks

- Chrome missing or will not start: `npx hyperframes browser ensure`, then `doctor --json` again.
- A render stalls (for example at the browser GPU check) or Chrome dies mid-capture: confirm `npx hyperframes browser path` is the bundled Chrome, then retry a draft with `--no-browser-gpu --workers 1`. Run one render at a time, and never start a retry while another render is still running.
- On macOS inside Codex's sandbox, every Chrome can die at startup (openai/codex#21292). That is the sandbox, not the install: say so, deliver the checked project, and render outside the sandbox (`/hyperframes-cli` references/doctor-browser.md).
- Name the kind of failure before fixing it: a certificate error such as `UNABLE_TO_VERIFY_LEAF_SIGNATURE` comes from the network or a proxy, and `EPERM` from a file another program holds or a folder you cannot write. Neither is fixed by reinstalling HyperFrames.
- Preview or render shows no motion and the console says GSAP failed to load: the scaffold loads GSAP from `cdn.jsdelivr.net`, which some networks block. Copy the `gsap.min.js` that ships inside the HyperFrames CLI package (`dist/vendor/npm/gsap@<version>/dist/`) into the project's `assets/vendor/`, point the script tag at it, and render again.
- FFmpeg installed but not found: open a new terminal or Codex session so the new PATH is read, then `doctor --json`.
