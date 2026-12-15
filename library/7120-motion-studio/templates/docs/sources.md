# Sources: FILL: piece title

> Every asset in build/ appears here with where it came from. Real sources only: the standards are in references/intake.md under "Source pack standards". Replace every `FILL:` before the style frames go out, and check from build/ with `Select-String -Path docs\sources.md -Pattern 'FILL:'`. Status is one of: planned, captured, in use, rejected. Sections marked [REQUIRED] may say "none" when that is the truth.

## Assets [REQUIRED]

| Asset | Origin | Path in build/ | Status | Notes |
|---|---|---|---|---|
| Logo | FILL: tokens.json key and source file | FILL: assets/logo/<key>.png | FILL | The real PNG, or vectors from tools/logo_vectors.py. Never recoloured. |
| Fonts | brands/<brand>/fonts via brand.json | fonts/ | in use | |
| FILL | FILL | FILL | FILL | FILL |

*Origins are specific: a URL with its capture date, a file path, a tokens.json key, or a tool with its prompt and job id. Photos carry their license. Rasterized slides and PDFs note their DPI.*

## Claims, numbers and scripture [REQUIRED]

| On screen | Source | Checked on |
|---|---|---|
| FILL | FILL | FILL |

*State any scale claim only with a source. Scripture is verbatim, with the translation named. Write "none" when the piece makes no claims.*

## Music and sound [REQUIRED]

| Item | Origin | License | Path in build/ | Notes |
|---|---|---|---|---|
| Score | FILL: ElevenLabs, vidIQ, score.py (synth and style), or the user | FILL | audio/score.wav | FILL: for ElevenLabs or vidIQ, the prompt, job id if any, date and credits spent |

## Fictional content [REQUIRED]

| Item | Check | Result | Date |
|---|---|---|---|
| FILL: e.g. a church domain shown on screen | `nslookup <domain>` | FILL: no answer means safe | FILL |

*Write "none" when the piece shows nothing fictional. A fictional domain that resolves to a real site gets replaced.*

## References [REQUIRED]

| Reference | Path in build/refs/ | Take | Don't take |
|---|---|---|---|
| FILL | FILL | FILL: pacing, type behaviour, palette, transitions, texture | FILL: content, logos, characters |

*Write "none" when no reference was used. For a video reference, point to the frame sheet from `python capture.py frames <video> --every 0.5`.*

## Capture log

*`python capture.py site <url>` appends a "Site capture" section below this line on every run: screenshots, logo candidates, colours and fonts. Keep those logs, and list what you actually used in the Assets table above.*
