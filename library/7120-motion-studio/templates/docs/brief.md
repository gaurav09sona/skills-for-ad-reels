# Brief: FILL: piece title

> How to fill this: every section marked [REQUIRED] gets an answer, or an assumption logged in section 14. Replace every `FILL:` before the style frames go to the user. `PENDING:` lines resolve later (their pick, their approvals) and must all be gone before delivery. Check from build/ with `Select-String -Path docs/brief.md -Pattern 'FILL:|PENDING:'`. Italic hints can stay or go. No em dashes.

| | |
|---|---|
| Project folder | FILL: absolute path |
| Brand kit | FILL: example, your own brand, or a client slug (brands/<brand>/tokens.json) |
| Piece type | FILL: meta-ad, sermon-bumper, product-reel, youtube-kit, explainer, loop or talking-head |
| Mode | FILL: guided (the user answered the intake) or autopilot |
| Brief written | FILL: date |

## 1. The job [REQUIRED]

FILL: one or two sentences. What the piece is, who asked for it, and the offer, landing page, series or campaign it serves.

## 2. Destinations and formats [REQUIRED]

| Destination | Format key | fps | finalize target | Primary |
|---|---|---|---|---|
| FILL | FILL | FILL | FILL | FILL |

*Sizes, safe rects, frame rates and file names: references/formats.md. Meta work ships as a 4x5 and 9x16 pair.*

## 3. Audience [REQUIRED]

FILL: who watches, where, sound on or off, and what they already know.

*Name the audience from the brand kit, and the room or feed it will see the piece in (sound on or off, viewing distance, age mix).*

## 4. Length [REQUIRED]

FILL: seconds, and why that length.

## 5. The one action or feeling [REQUIRED]

FILL: the single thing the viewer does or feels at the end. One.

## 6. The message in one sentence [REQUIRED]

FILL: if the viewer remembers one sentence, it is this one.

## 7. Brand system [REQUIRED]

| | |
|---|---|
| Kit | FILL: brands/<brand>/ (tokens.json and brand.md), or a captured client kit |
| Canvas and accent | FILL: token names and hex |
| Fonts by role | FILL: e.g. display Raleway 900 italic, body Hanken Grotesk |
| Logo | FILL: tokens.json logo key, or "none" (church sermon bumpers carry no logo) |
| Open brand questions | FILL: e.g. the video body face (taste.md), or "none" |

## 8. Sources [REQUIRED]

FILL: a short summary of the source pack: logo file, fonts, captured screens, photos, scripture, references. The full list lives in docs/sources.md.

## 9. Style [REQUIRED]

| | Direction A | Direction B |
|---|---|---|
| Named style (references/styles.md) | FILL | FILL |
| The feel in one line | FILL | FILL |
| References: take, and leave | FILL | FILL |
| Stills | FILL: out/stills/... | FILL |
| How it differs from the last three ledger rows for this brand and type | FILL | FILL |

Chosen: PENDING: the direction, who chose it (the user, or you on autopilot with the reason) and the date. Then write docs/style_guide.md.

## 10. Sound [REQUIRED]

FILL: `audio.mode` and style, bpm, key, chord plan, the SFX palette and the loudness target. For ElevenLabs or vidIQ: the prompt, the duration asked for and the date (social pieces use ElevenLabs). For a supplied track: the file, its license and its measured BPM. Details: references/sound.md.

## 11. Approved on-screen copy [REQUIRED]

| # | Exact text | Words | Hold (s) | Voice check |
|---|---|---|---|---|
| 1 | FILL | FILL | FILL | FILL: copy/voice pass, or the brand kit's voice rules |

*Every line in screen order, scripture included with its translation and reference. Holds follow references/house-rules.md.*

Copy status: PENDING: approved by the user on <date>, or assumed on autopilot.

## 12. Must include [REQUIRED]

FILL: facts, lines, assets or people the user asked for. Write "none given" if none were given.

## 13. Must avoid [REQUIRED]

FILL: avoids for this piece. Write "none given" if none were given.

*Standing rules already live in taste.md and the brand.md files. Don't copy them here.*

## 14. Assumptions [REQUIRED]

FILL: every answer you assumed instead of asking, one per line, each with its reason. Write "none" only when the user answered everything.

*On autopilot, these go at the top of the delivery message so the user can correct them.*

## 15. Deadline [REQUIRED]

FILL: the date and what must be ready by then, or "none given".

## 16. Approvals log [REQUIRED]

| Date | What the user approved | How | Notes |
|---|---|---|---|
| PENDING: | Style direction | AskUserQuestion | |
| PENDING: | On-screen copy | | |
| PENDING: | Draft cut: pacing and sound | | Write "skipped, autopilot" when it was. |
| PENDING: | Final delivered | | |

*Add a dated row for every other approval: a variant, a recut, a re-render. Every approval the user gives lands here (house-rules.md).*
