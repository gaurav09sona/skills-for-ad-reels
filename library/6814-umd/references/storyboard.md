# Storyboard and motion score

Use when: step 3 (storyboard) and step 4 (choreography) of `/create`.

`storyboard.md` is read by people and by `tools/storyboard.mjs`. It holds three parts.

## 1. Beats to shots
Turn the claim into beats (what the viewer learns, in order), then beats into shots. One shot, one job. Vary shot length on purpose and plan at least one **designed hold** (a still moment with a reason, right before the biggest beat).

Write the **ground plan** (the order of backgrounds and what each change means) and mark every shot **dense** or **empty**; avoid two dense chapters in a row ([craft devices](craft-devices.md)).

## 2. The `shots` block (machine-readable)
Exactly one fenced block tagged `shots`, a JSON array. Fields are all required:

````
```shots
[
  { "id": "s1", "startSec": 0, "endSec": 3.5, "mode": "blend",
    "modeReason": "form is the claim, type sits in depth",
    "claim": "It folds flat", "layout": "type-left-object-right",
    "camera": "slow-orbit", "transitionOut": "camera-push",
    "productLink": "the panels hinge like the product", "payoff": "scale change: object to its facts" }
]
```
````

- `productLink` (required): how this shot's motion comes from the product's own verbs. `payoff` (required; `end` on the last shot): what the join gives the viewer that a hard cut would not ([transitions](transitions.md)).
- `mode`: `2D`, `3D`, `blend` or `footage` (filmed shots; `productLink` and `modeReason` are then optional). A `3D` or `blend` shot needs a non-empty `claim` and `modeReason`.
- `transitionOut`: name the technique and what is carried (`camera-through-type`, `numeral-scale-becomes-ground`, `match-cut-position`); see [transitions](transitions.md). A bare `fade` or `slide` needs a reason.
- `holds` (optional): `[{ "from": 1.9, "to": 3.2, "why": "the title is read" }]`, in film seconds. The report treats these as intent; every other still stretch over 1.5 s is dead air. Small motion on a large ground also counts as still.
- `layout`, `camera`: short labels. The slideshow check compares them, so name differences honestly (do not rename a repeat to hide it).

## 3. Per-shot notes (beneath the block)
For each shot: shot size, angle and the **hero frame** ([shots and time](shots-and-time.md)), composition (the one focal point, scale contrast, safe area, what was removed), colour carried or changed, type behaviour and why, the audio role (riser, whoosh, impact, none), state changes (what appears, moves, changes identity), and the cue it lands on. Kinetic type and logo screens: see their references.

## 4. Motion score
The motion score lives in `score.json` and `style.json`; the shapes are in [motion tokens](motion-tokens.md). It lists each animated element with its role, token, start frame and declared holds. Overlap and stagger are declared, not accidental.

## 5. Asset ledger (`assets.md`)
| Asset | Used in shots | Source and rights | Exists? | Resolution | If missing |
|---|---|---|---|---|---|
Every asset maps to a shot. A missing asset marks the shot **BLOCKED**: ask for it or choose a real substitute (real footage, licensed or generated image, type at full scale). Never draw a stand-in or invent proof.

## 6. Style frames
Three looks of the key moment, then one hero frame at full quality ([look development](look-development.md)). It is the standard for every other shot.

## Check
Run `tools/report.mjs` with the project directory: it parses the `shots` block and runs the slideshow check.

## `contract.json`
All fields are optional, but an unset field is not checked:
```
{ "width": 1920, "height": 1080, "fps": 30, "codec": "h264", "pixFmt": "yuv420p", "audio": true,
  "minDurationSec": 29.9, "maxDurationSec": 30.1,
  "loudness": { "integrated": -14, "tolerance": 2, "truePeakMax": -1 }, "noBrand": "reason, when there is no brand.json" }
```
