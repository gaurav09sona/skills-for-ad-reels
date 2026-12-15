# Changelog

## 1.1.0 — character variants

- Added `CHARACTERS`: named presets (`classic`, `red`, `white`, `woman`)
  that switch stroke color and/or layer a purely decorative accessory
  (skirt, ponytail) on the same skeleton — no per-character rig or pose
  library fork. Switch by pointing `STYLE` at a different `CHARACTERS`
  key.
- Added `drawAccessories()`, reading joint positions `render()` already
  returns (`hip`, `headCenter`, `footL`, `footR`) — accessories never
  touch a bone length or joint angle.
- `render()` now also returns `headCenter` (the head circle's actual
  center), needed for accessory placement.
- New reference doc: `references/characters.md`.

## 1.0.1 — fix backward-pointing feet

- Fixed `footBend` sign in every pose preset and in `renderWalk()`: the
  toe segment was pointing behind the ankle (against the direction of
  travel) instead of forward, giving feet a bent/flipper-like look. The
  ankle position itself was always correct (IK-guaranteed); only the
  cosmetic foot segment was backward. See the new pitfall #4 in
  `references/techniques.md`.

## 1.0.0 — initial release

- Jointed 2D stick-figure rig in `assets/starter.html`: forward
  kinematics for torso/head/arms, analytic 2-bone inverse kinematics for
  legs (`solveLegIK`).
- Deterministic, foot-locked walk cycle (`gaitFoot`): a pure function of
  time that keeps the stance foot's world position fixed while the body
  walks over it, derived and verified in
  `references/rig-architecture.md`.
- Pose library (`POSES`): stand, wave (up/down), point, cheer, crouch,
  jump-peak. All legs posed via ground-relative foot targets, never raw
  angles.
- Demo timeline: idle → wave → crouch → walk across stage → jump → cheer,
  fully scrubbable via `?debug=1`.
- Verification script `scripts/snap.mjs`: screenshots key seconds and
  automatically asserts stance-phase feet sit exactly on the ground
  line.
- Reference docs: rig architecture (with the exact IK sign-error and
  GSAP object-tweening bugs hit and fixed while building this, kept on
  record), anatomy/proportions/restyling, pose library usage, and
  polish/pitfalls.
