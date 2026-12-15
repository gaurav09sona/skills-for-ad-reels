# Third-party notices

tastyvideo's own code and docs are MIT licensed (see `LICENSE`). The items below are third-party material that is
bundled, downloaded by setup, or credited.

## Bundled

| Item | Where | Licence |
|---|---|---|
| Fraunces typeface (Copyright 2018 The Fraunces Project Authors, https://github.com/undercasetype/Fraunces) | `scripts/picturebook/public/fonts/Fraunces.ttf`, `Fraunces-Italic.ttf` | SIL Open Font License 1.1, full text in `scripts/picturebook/public/fonts/OFL.txt` |
| Kalam typeface, Bold, latin subset (Copyright (c) 2014 Indian Type Foundry, https://github.com/itfoundry/kalam) | `templates/sketchbook/fonts/kalam-700-latin.woff2` | SIL Open Font License 1.1, full text in `templates/sketchbook/fonts/OFL.txt` |
| Kalam typeface, Regular and Bold (Copyright (c) 2014 Indian Type Foundry, https://github.com/itfoundry/kalam) | `templates/dark-motivational/fonts/Kalam-Regular.ttf`, `Kalam-Bold.ttf` | SIL Open Font License 1.1, full text in `templates/dark-motivational/fonts/OFL-Kalam.txt` |
| Nunito typeface, variable (Copyright 2014 The Nunito Project Authors, https://github.com/googlefonts/nunito) | `templates/dark-motivational/fonts/Nunito.ttf` | SIL Open Font License 1.1, full text in `templates/dark-motivational/fonts/OFL-Nunito.txt` |

## Installed by `scripts/setup.sh` or `npm install` (not bundled)

| Item | Licence |
|---|---|
| playwright-core | Apache-2.0 |
| p5.js (painted-brush starter) | LGPL-2.1 |
| p5.brush (painted-brush starter) | MIT |
| puppeteer-core (painted-brush starter) | Apache-2.0 |
| vite, typescript (picture-book starter) | MIT / Apache-2.0 |
| numpy, scipy, soundfile, soxr, pillow, numba | BSD-style / MIT / LGPL (see each package) |
| kokoro-onnx (code) and the Kokoro-82M model files `kokoro-v1.0.onnx`, `voices-v1.0.bin` (downloaded from the kokoro-onnx GitHub release) | MIT (kokoro-onnx), Apache-2.0 (Kokoro model) |
| edge-tts | LGPL-3.0 (uses Microsoft Edge's online voices; check the service terms for your use) |
| faster-whisper (and the Whisper model it downloads) | MIT |

## Loaded at runtime from Google Fonts (not bundled)

Permanent Marker and Nunito (painted-brush starter): SIL Open Font License 1.1.

## Optional sample libraries (`scripts/audio/sampler.py`, downloaded by the user, not bundled)

VS Chamber Orchestra: Community Edition and the Versilian Community Sample Library (Versilian Studios), FreePats,
Karoryfer Samples: CC0 1.0. "Salamander Grand Piano V3" by Alexander Holm: CC BY 3.0. "MuldjordKit" by Lars Muldjord
(drumgizmo.org), FreePats version: CC BY 4.0. CC BY material must be credited in any film that uses it;
`sampler.py` prints the credit lines.

## Credited methods

- `references/story/script-writing.md` is adapted (paraphrased) from Kallaway, "How To Write A Killer Script That
  Keeps Viewers Hooked".
