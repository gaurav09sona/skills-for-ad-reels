# Troubleshooting

Real failures met while building and testing this skill, with the fix that worked.

## Setup

| symptom | cause | fix |
|---|---|---|
| `npx hyperframes` fails or is very slow the first time | npx downloads the CLI (and Chrome for rendering) once | wait; check Node is 22+ (`node --version`); `node <skill>/scripts/check-setup.mjs` |
| `Chrome not found` from a tool | HyperFrames has not fetched its browser yet | `npm run hf -- browser ensure`, or set `CHROME=/path/to/chrome` |
| `puppeteer-core is not installed` | `npm install` never ran in the project | `npm install` in the project folder (new-project.mjs does it) |
| `ffmpeg: command not found` | not installed, or not on PATH in this terminal | macOS `brew install ffmpeg`; Windows `winget install Gyan.FFmpeg` then a NEW terminal; Linux `sudo apt install ffmpeg` |
| `No such filter: 'drawtext'` if you try labels in ffmpeg | many ffmpeg builds (Homebrew's included) ship without freetype | the tools never use drawtext: contact-sheet labels are drawn by Chrome (`tools/sheets.mjs`); without Chrome the sheets are unlabelled (tile k of sheet n is (n - 1) x 10 + k x 0.5 seconds) |
| `.sh` tools fail on Windows | no bash | run them in Git Bash (comes with Git for Windows) or WSL |

## Build

| symptom | cause | fix |
|---|---|---|
| `SIGN-OFF: the film is 26.5s, the brief asks for 30s` | the beats do not add up to the length | add or remove the beats it names (story-and-tempo.md has budgets) |
| `tempo: GAPS over 1.2s without a hit` | a long hold with nothing landing | fewer beats on that scene, more words or shots, or a scene that moves more |
| `contrast: LOW ...` | a text colour too close to its background (usually a brand colour) | another look, `"useBrandAccent": false`, or better colours in `brand.colors` |
| `a stat needs a source` | a number with no origin | put where the site publishes it in `source`, or drop the scene. Never invent one |
| `an em dash made it into the page` | copy with an em dash | use a comma, a colon or a full stop |
| `no capture named "x"` | the shot name does not match a file in `captures/*/` | read `captures/shots.json` for the names; run `node tools/capture.mjs <url>` |
| the brand font does not show | not fetched, or not on Google Fonts | `node tools/fetch-font.mjs "Family"`; if it is not on Google Fonts keep the look's fonts |
| `no beat grid for the music yet` | the beat file is made from the page, so it needs one build first | `node build.mjs`, `npm run hf -- beats .`, `node build.mjs` |

## Lint and check

| message | meaning / fix |
|---|---|
| `composition_file_too_large`, `timeline_track_too_dense`, `nested_structure_needs_subcomposition` | expected warnings for a generated single-file film: 0 errors is the bar |
| `font_family_without_font_face` | a font named in CSS without an @font-face. Every font here has one (`snippets/base.html`); a new font needs its own rule and file (fetch-font.mjs writes both) |
| `text_occluded ... inside #...-cv` | text under a canvas. Covers are hidden once they have opened; a canvas painter of your own should be gated the same way (`ctx.gate`) |
| `content_overlap` between two words of one headline, or two labels swapping in place | usually intended: mark the element `data-layout-allow-overlap` (the painters do this on their own words) |
| contrast failures | fix the tokens (looks.md); the build's contrast line catches most first |
| `gsap_non_transform_motion` (hand-written tweens) | animate `x`, `y`, `scale`, never `left`, `top`, `width`, `fontSize`, `letterSpacing` |
| `overlapping_gsap_tweens` | two tweens on one property of one element overlap: start the second after the first ends |
| `gsap_cold_seek_hidden_fromto_missing_reveal` | a `fromTo` from `opacity: 0` needs `opacity: 1` in the TO vars |

## The GSAP and painter rules (for anything you write by hand)

- `tl.fromTo`, never `tl.from`: `from` renders its start state when created and breaks when a renderer seeks out of order.
- Put `opacity: 1` in the TO vars of any reveal: a cold render worker restores the authored hidden state.
- A `fromTo` renders its FROM state before it starts (immediateRender). If that state is visible and on screen, add
  `immediateRender: false`. In 9:16 this bites hardest: a scene "pushed in from y 1080" sat opaque over the bottom half
  of every frame from frame 0.
- No overlapping tweens on one property of one element; no `repeat: -1` (compute the repeats); no `Math.random`,
  `Date.now` or a timer. Seed randomness (`U.rng`).
- Painters are pure functions of time: build the DOM once, pose it from the local time, read layout inside the painter.
- A child set to `visibility: visible` shows through a clip the runtime has hidden: use `""` or `inherit`.
- All motion lives on the one paused timeline registered on `window.__timelines`. Nothing async while it is built.

## Snapshots and renders

| symptom | cause | fix |
|---|---|---|
| snapshot frames come out blank (only a caption or the background) while the render is fine | a snapshot quirk in some CLI versions | try another version for the snapshot, e.g. `npx --yes hyperframes@0.8.30 snapshot . --at 1,2 --describe false`, and confirm on the render (`ffmpeg -ss 3.2 -i renders/draft.mp4 -frames:v 1 frame.png`) |
| the render finished but the file is not where you expected | `--output` is relative to the folder you ran the command in | run every command from the project folder, or pass an absolute path |
| `render` returned without writing the file (rare) | a hiccup after the browser download | run it once more |
| a render is slow or runs out of memory | many Chrome workers | `--workers 1` or `--low-memory-mode`; draft quality while iterating |
| the render is quieter than expected | renders are not loudness-normalised | `tools/loudness.sh` on the final (audio.md) |
| `qa_scan` says `black` on a dark scene with a little text | blackdetect counts a near-black frame with very few bright pixels | look at the sheet: a real blank frame is a bug; a small word on ink is fine |
| `qa_scan` says `silence` in a film with effects only | gaps between effects | expected without music; add music or ignore |

## Captions and safe zones

- Captions must never sit under the platform's buttons: the build puts them in the caption band (9:16: a bar 880px
  wide from x 60, bottom 420px) and keeps readable content above it when `"captions": true`.
- Prove it: `bash tools/safe_zones.sh renders/draft.mp4 qa/zones` and read the sheet (safe-zones.md).

## Narration

| symptom | cause | fix |
|---|---|---|
| `The kokoro-onnx package is not installed` | the local voice needs Python packages | a venv with `kokoro-onnx soundfile`, then `HYPERFRAMES_PYTHON` (audio.md) |
| `Error processing file '.../espeak-ng-data/phontab'` | the venv's path is too long for espeak-ng (over about 140 characters) | make the venv at a short path, e.g. `~/.venvs/kokoro` |
| `whisper-cpp not found` | no transcriber | macOS: `brew install whisper-cpp` (transcribe tries this itself); Linux and Windows: install git and cmake and it builds it, or see github.com/ggml-org/whisper.cpp |
| a caption word is misspelled | the transcriber's spelling | `narrate.mjs` swaps in your script's words when they line up; fix the rest in `assets/vo/sNN.json` |
| the narrator changed voice | a different `voice` on a later run | one voice in scenes.json; `node tools/narrate.mjs --force` remakes every line |

## Capture

| symptom | cause | fix |
|---|---|---|
| a thin capture (few screenshots, `Dropped` counts) | a dynamic page, a slow CDN, a bot wall | read the contact sheets; raise `--timeout`; capture another page; use the user's own screenshots with `img` |
| a banner or chat bubble in a still | a selector the tool does not know | `node tools/capture.mjs <url> --hide ".their-banner,#chat"` |
| a target is missing from shots.json | not in the viewport at that scroll, or not a filled / bordered button | pick another target, or give `zoom` / `highlight` a rectangle `[x, y, w, h]` in CSS px read off the PNG |
