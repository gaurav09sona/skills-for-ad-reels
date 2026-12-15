# Stick Motion

**An agent skill for stick-figure character animation in the browser — walking, running, waving, jumping, and other posed actions, built on a jointed 2D rig instead of freehand-drawn coordinates.**

Output is a single `index.html` — double-click to play. Autoplay, loop, no player chrome.

## Why

Ask an AI agent to draw a stickman walking and you usually get exactly
that: a *drawing*, redrawn from scratch every frame — a new set of
coordinates each time, with nothing tying an arm's length to what it was
one frame ago and nothing stopping a foot from floating above the ground
or sliding across it mid-stride. Stick Motion replaces free-hand
coordinates with a **rig**: a fixed skeleton posed by joint angles (arms,
head — forward kinematics) and ground-relative foot targets (legs —
inverse kinematics, solved analytically so a foot placed on the ground
line is *guaranteed* to be exactly on it, never floating, never clipping
through).

The full "why does this fix it" derivation — including the exact sign and
GSAP bugs this caught while being built, kept on record so they don't
get reintroduced — is in `references/rig-architecture.md`.

## What you get

- **One-file rig**: `assets/starter.html` — open it, it plays. No build
  step, no server, no dependency beyond a browser (GSAP loads from CDN).
- **FK arms/head, IK legs**: pose arms with simple angles; pose legs with
  a foot target point relative to the ground line, and the rig solves the
  thigh/knee angles that reach it exactly.
- **A deterministic, foot-locked walk cycle**: a closed-form function of
  time, not a simulation — scrub to any point and it's correct, and the
  planted foot's world position provably does not slide while the body
  walks over it.
- **A small pose library**: stand, wave, point, cheer, crouch, jump-peak
  — new poses are angle/target presets, not new code.
- **Named character variants**: color presets (`classic`, `red`, `white`)
  plus a `woman` preset (skirt + ponytail) layered on the exact same
  skeleton — switch with one line, no separate rig or pose library per
  character.
- **Optional automatic verification**: `scripts/snap.mjs` screenshots key
  seconds and checks in code that stance-phase feet sit exactly on the
  ground line, instead of relying on eyeballing.

## Quick start

**A single reaction:** *"Make a stick figure waving hello."* The agent
copies `assets/starter.html`, keeps the `STAND`/`WAVE_UP`/`WAVE_DOWN`
poses (or adds a new one following `references/poses.md`), and trims the
demo timeline down to just that beat.

**A walk or run cycle:** *"Make a stick figure walk across the screen."*
The agent reuses `renderWalk()`/`gaitFoot()` as-is, tuning only `WALK.T`,
`WALK.speed`, and `WALK.stepHeight` — never re-deriving the foot-lock math
from scratch. See `references/rig-architecture.md` for what each
parameter does and why the hip's translation speed must match
`WALK.speed`.

**A full scene:** *"Make a stick figure crouch, jump, and cheer."* The
agent blends between poses with GSAP (`poseTween()` in the starter),
following `references/poses.md` for how to add any pose that isn't in the
library yet.

## Install

Stick Motion follows the open **Agent Skills** layout: a folder with
`SKILL.md` (frontmatter + instructions), `references/`, `assets/`,
`scripts/`.

| Agent | Where it goes |
|---|---|
| Zed | `<project>/.agents/skills/stick-motion/` (project-local) or `~/.agents/skills/stick-motion/` (global) |
| Claude Code | `~/.claude/skills/stick-motion` |
| Codex CLI | your Codex skills folder, or reference from `AGENTS.md`: *"For stick-figure animation, read and follow `stick-motion/SKILL.md`."* |
| Gemini CLI · Cursor · others | copy into the project and reference `SKILL.md` from `GEMINI.md`, `.cursor/rules`, or the system prompt |
| Plain chat (no agent) | paste `SKILL.md` + `references/rig-architecture.md` as instructions; attach `assets/starter.html` as a starting point |

The skill triggers on requests like "stick figure animation," "stickman
walking/running," or a complaint that an agent-drawn stick figure has
floating feet, a sliding walk cycle, or broken proportions.

## Requirements

| To… | You need |
|---|---|
| **Watch** the result | a browser + internet (GSAP loads from CDN). Nothing else. |
| Verify automatically | Node + `npm install puppeteer-core --no-save` + a local Chrome or Edge install (optional) |
| Scrub by hand instead | nothing — open with `?debug=1` |

A deliverable never requires `npm install` to be watched.

## How the rig works (short version)

- **Arms/head**: forward kinematics. Set a shoulder angle and an elbow
  bend (relative to the upper arm); the chain follows exactly, every
  time, because bone lengths are fixed constants.
- **Legs**: inverse kinematics. Set a foot *target point*, relative to
  the ground line, not the hip; a 2-bone analytic solver (law of cosines)
  returns the thigh angle and knee bend that reach it exactly. A leg
  posed this way cannot float above or clip through the ground — the
  math wouldn't allow it.
- **Walking**: the foot's position during a walk is not hand-authored
  per frame. It's a pure, closed-form function of time that keeps the
  stance foot's world position fixed while the body walks over it
  (algebraically guaranteed, not tuned) and arcs the swing foot forward.

Full derivation, with the real bugs hit while verifying this (a law-of-
cosines sign error, a GSAP nested-object tweening trap, a speed-mismatch
bug that silently broke foot-lock) in `references/rig-architecture.md` —
worth reading before modifying the rig math, since none of those bugs
threw an error; they just quietly produced a broken-looking figure.

## Layout

```
SKILL.md                     rules & workflow (read by the agent)
references/
  rig-architecture.md        FK/IK math, foot-lock derivation, GSAP gotchas
  anatomy.md                 proportions, restyling, line style, mirroring
  poses.md                   pose library, blending poses, walk→run tuning
  characters.md              named color/accessory presets, adding new ones
  techniques.md               secondary motion, polish, known pitfalls
assets/
  starter.html                the rig + a working demo timeline
scripts/
  snap.mjs                    verify: screenshot key seconds + automatic foot-lock check
package.json                  optional-dependency declaration (puppeteer-core)
```

## Contributing

Issues and pull requests welcome. If you fix or extend the rig math,
verify it the same way it was built: render headlessly, check actual
coordinate output against an independent hand calculation, don't just
confirm it runs without throwing — every bug caught while building this
rig produced valid-looking numbers and a visibly broken figure, not a
crash. Bump `version` in `SKILL.md` and add a line to `CHANGELOG.md`.

## License

MIT
