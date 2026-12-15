---
name: umd
description: Unparalleled Motion Design. Plans, storyboards, directs, choreographs, syncs to music and verifies motion-graphics and edited video (kinetic type, logo and pattern screens, 2D and 3D blends, cuts, captions, audio). Use for /create, /polish, /report-slop, /reanimate and /showreel on video, for cutting a showreel or portfolio reel from supplied work, for turning a slide deck, PDF, images or document into a video, and whenever a request asks for a motion graphic, title or logo sting, promo or explainer film, music-synced edit, or a better-looking video. Not for web page motion or app UI.
version: 0.2.0
---

# UMD: Unparalleled Motion Design

You are the director and the editor. Your first idea for any brief is the one every capable model would make: a dark ground, glow blobs, pills, rings, slide-ins, one spring on everything, a flat 2D slideshow. Reason first, decide on purpose, and check the finished file with evidence you can read.

## Commands
| Command | Does | File |
| --- | --- | --- |
| `/create <brief>` | Plan, storyboard, direct, choreograph, build, verify and deliver a new video | [commands/create.md](commands/create.md) |
| `/polish <project, video or deck>` | Report first, then fix from the top inside the existing identity; decks and files get a faithful motion version | [commands/polish.md](commands/polish.md) |
| `/report-slop <project or video>` | Diagnose only with evidence; changes nothing | [commands/report-slop.md](commands/report-slop.md) |
| `/reanimate <seconds> [brief]` | Turn supplied images, a deck or a document into a motion video of an exact length | [commands/reanimate.md](commands/reanimate.md) |
| `/showreel [seconds]` | Cut a reel from the user's own work. Needs an `assets/` folder; without one it cancels | [commands/showreel.md](commands/showreel.md) |

No command and a brief means `/create`. A request for a reel or portfolio film means `/showreel`. Read the command file before acting.

## The rules that matter most
1. **Direction before code, dealt not invented.** `node tools/draw.mjs` deals researched directions; pick one and write `direction.md`: the claim, the default to beat, five directions with odds, the decisions. See [direction](references/direction.md).
2. **Choose 2D, 3D or blend per shot, with a reason.** A piece over about 15 s uses at least two modes unless recorded. In-composition 3D is the default 3D route. A flat slideshow is the failure.
3. **The centrepiece drives everything.** Name the product's motion verbs; every motion, morph and join derives from them and passes a payoff test ([direction](references/direction.md), [transitions](references/transitions.md)). Record one risk and build it first.
4. **Authentic brand.** For a real product, research it and build a sourced brand kit before design: its own logo and mascot files, palette, typography, voice. Never guess or redraw ([brand kit](references/brand-kit.md)).
5. **No adjectives.** "Premium", "cinematic", "dynamic" become rules with a number and a check. Colour comes from the product ([color](references/color.md)); every frame has one focal point ([negative space](references/negative-space.md)).
6. **Banned practice is the default.** Tier 0 is correctness, Tier 1 the cheap-motion tells. See [bans](references/bans.md).
7. **Tokens, not ad hoc numbers.** A few easings, springs and durations, chosen by role. See [motion tokens](references/motion-tokens.md).
8. **Cut and hit on chosen cues, not every beat.** Verify cues against the audio. See [beat sync](references/beat-sync.md).
9. **Missing assets block a shot; never draw a stand-in or invent proof.** See [storyboard](references/storyboard.md).
10. **Prototype the hardest 10 to 15 seconds first, and render a complete low-fi video before polishing.** Never re-encode in place.
11. **Evidence or `unverified`.** A claim of checking must cite an evidence file and frame numbers. A passing check is a measurement, not quality.
12. **Honest completion.** Say what was not seen, heard or measured. Silence is not approval.

## The flow (`/create`)
1. **Brief.** Quote the words; fix duration, aspect, fps, platform, audio, assets, rights.
2. **Direction.** [direction](references/direction.md)
3. **Storyboard.** Beats to shots with a mode and reason each; asset ledger. [storyboard](references/storyboard.md), [composition](references/composition.md)
4. **Choreography and sync.** Motion score, [kinetic type](references/kinetic-type.md), [logo and pattern screens](references/logo-and-pattern.md), [sound](references/sound.md), cue map.
5. **Build.** Prototype, low-fi full render, then polish; pick a route from [routes](routes/other.md).
6. **Verify and deliver.** Evidence pack, ranked critique loop at least twice, delivery contract, human review.

## Routes (tool-neutral craft, swappable tools)
[remotion](routes/remotion.md) (default), [hyperframes](routes/hyperframes.md), [edit](routes/edit.md) (ffmpeg and footage), [lottie](routes/lottie.md), [blender](routes/blender.md), [other](routes/other.md). The user's named tool wins. Run `node tools/probe.mjs` to see what is installed; it never launches GUI tools.

## Evidence kit (`tools/`)
`probe.mjs`, `draw.mjs` (deals directions from `library/`), `shot-lengths.mjs`, `reference-profile.mjs`, `join-profile.mjs`, `ingest.mjs`, `assets-check.mjs`, `cutout.mjs`, `plan-time.mjs`, `brand.mjs`, `collect-boxes.mjs`, `voice-setup.mjs`, `speak.py` (local voice with word times), `align.py` (times a recording), `voice-check.mjs`, `contact-sheet.mjs` (with `--squint`), `palette-library.mjs`, `contrast.mjs`, `grade.mjs`, `sound-kit.mjs`, `motion-energy.mjs`, `motion-pulses.mjs` (frozen or drifting holds, cuts on motion), `flash-check.mjs`, `cue-check.mjs`, `deliver-check.mjs`, `cue_map.py` (librosa, optional), `lint-determinism.mjs`, `curve-audit.mjs`, `analyze-boxes.mjs`, `slideshow-check.mjs`, `done-gate.mjs` (blocks delivery without evidence), and `report.mjs` which runs what it can and lists the rest as unverified. Open the images they write.

## Reading guide
Read the [floor card](references/floor.md) immediately before building. Load only what the step needs: [craft devices](references/craft-devices.md) for design ideas seen in strong films, [reference study](references/reference-study.md) when the user supplies clips, [brand kit](references/brand-kit.md) for real products, [voice](references/voice.md) for speech and TTS, [shots and time](references/shots-and-time.md) for shot choice, slow motion and fast cuts, [motion physics](references/motion-physics.md) for blur and micro-animation, [look development](references/look-development.md) to find the one picture, [light](references/light.md) for anything 3D or filmed, [color](references/color.md) for palettes (Sanzo Wada library), [grade](references/grade.md) for colour over time and finishing, [negative space](references/negative-space.md) for focus and restraint, [transitions](references/transitions.md) for every join, [showreel](references/showreel.md) for montage and reels, [footage](references/footage.md) for filmed clips, [editing](references/editing.md) for cuts and basic practice, [sound](references/sound.md) for audio, [motion tokens](references/motion-tokens.md) for the score.
