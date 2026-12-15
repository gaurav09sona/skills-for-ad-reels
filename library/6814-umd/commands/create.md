# /create

Use when: the user wants a new motion-graphics or edited video. Follow the six steps in order; each has an oracle. Do not skip the direction or the critique loop. Keep the three records short: `direction.md`, `storyboard.md`, `assets.md`.

## Before you start
Run `node tools/probe.mjs` to see what is installed; pick a route ([other](../routes/other.md) explains how, the user's named tool wins). Missing tools: say what you cannot do.

## 1. Brief and brand research
If the piece is about a real product or brand, **research it and build an authentic brand kit first** ([brand kit](../references/brand-kit.md)): product facts, then brand sources in order (supplied files, the installed product's own assets, official pages, ask the owner), then `brand.json` with a source for every value. If the user supplies reference clips, study them first ([reference study](../references/reference-study.md)). Quote the user's words. Fix duration, aspect, fps, platform, audio and its rights, assets supplied, and who can answer questions. Separate verifiable requirements from creative direction.
Oracle: explicit choices are quoted; abstract words are grounded or flagged; `node tools/brand.mjs validate brand.json` passes (or the kit is marked unverified and the piece type-only). Ask once only if a missing fact changes the work.

## 2. Direction
List the **inventory** and **deal** directions (`node tools/draw.mjs`), then write `direction.md` ([direction](../references/direction.md)): the claim, the **centrepiece and its motion verbs**, the **risk** (built first), **one memorable picture and three compared looks** ([look development](../references/look-development.md)), two or three [craft devices](../references/craft-devices.md), the default to beat, five directions with odds, the decisions table, the 2D/3D/blend stance. Choose the palette from the product's own pigment ([color](../references/color.md), `node tools/palette-library.mjs for <hex>`) and set the noise budget ([negative space](../references/negative-space.md)).
Oracle: every decision names a fact or a need; every colour has a source, role and reason.

## 3. Storyboard
Beats to shots with `mode`, `modeReason`, `productLink` and `payoff` per shot, shot size and angle and the hero frame ([shots and time](../references/shots-and-time.md)), the ground plan, a designed hold before the biggest beat, composition per shot ([storyboard](../references/storyboard.md), [composition](../references/composition.md)), and `assets.md`. Plan the cuts with [editing](../references/editing.md) and **every join with [transitions](../references/transitions.md)**: name what is carried across each one in `transitionOut`; a piece of stock fades and slides is a slideshow.
Oracle: the slideshow check is clean or each flag is explained; every asset exists or its shot is BLOCKED. **Show the storyboard to the user and wait for approval** when a human is present; if not, say review was waived.

## 4. Choreography and sync
Define `style.json` tokens and `score.json` ([motion tokens](../references/motion-tokens.md)); choose a type pattern for each text block ([kinetic type](../references/kinetic-type.md)); plan logo and pattern screens ([logo and pattern](../references/logo-and-pattern.md)); plan the sound system ([sound](../references/sound.md)); if the audio is speech or TTS, follow [voice](../references/voice.md) (the voice is the clock) and keep `voice.json`; apply [motion physics](../references/motion-physics.md) (smooth settles, motion blur, the product's own physics). If the piece is audio-led, run `python tools/cue_map.py <audio> --out cues.json --png cues.png`, **open the image**, and verify the cues you rely on ([beat sync](../references/beat-sync.md)).
Oracle: `tools/curve-audit.mjs` logic is clean (via the report); cues used have a role.

## 5. Build
Read the [floor card](../references/floor.md) first.
1. Render the **hero frame** of the chosen look ([look development](../references/look-development.md)); light it first ([light](../references/light.md)).
2. **Prototype the hardest 10 to 15 seconds** and show its contact sheet before extending.
   In Remotion, start signature joins from the tested [recipes](../library/recipes/README.md).
3. Render a **complete low-fi video** to a new path. It is your safe deliverable.
4. Polish copies; never re-encode or overwrite in place. Before every render run `tools/lint-determinism.mjs` (Tier 0).
Oracle: the low-fi file passes `tools/deliver-check.mjs --draft` (same shape, smaller size allowed); the prototype was approved or its review waived.

## 6. Verify and deliver
Run `node tools/report.mjs <video> --project <dir> --contract contract.json --out evidence/round-1`. Open the contact sheet and the motion curve, and view a squint sheet (`tools/contact-sheet.mjs <video> --out <dir> --squint`) for focal point and negative space. Rank findings (4 floor broken to 1 polish), fix from the top by cause, re-render to a new path, run again. **At least two loops**, then stop when nothing above polish remains. Cap repairs at two attempts per finding; then report and ask.
Final encode, report on that exact file, then `node tools/done-gate.mjs <video> --project <dir> --evidence <last report>`: **do not deliver while it says BLOCKED**. With no brand, put `"noBrand": "<reason>"` in `contract.json`. Present the work with evidence; silence is not approval.

## Lean mode (small budget, or the user is away)
Same order and the same gate, less of everything: one page for direction and storyboard together in their two files, one risk, at most four shots, one low-fi render with one 36-frame sheet, one fix round, one final. No subagents, no second direction. Say that it was lean. When nobody can answer, take the choice that is easiest to undo and list it; still stop for missing rights, a missing brand asset, or anything that publishes or costs money.

## Final message (plain words)
Three sentences: the claim and how the video serves it, the boldest decision, what to look at first. Then list what was **not** verified (audio sync, anything not opened). No rule ids.
