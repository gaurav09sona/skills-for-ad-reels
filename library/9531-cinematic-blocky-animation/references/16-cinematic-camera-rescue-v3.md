# V3 cinematic camera rescue
Use this when a render feels shaky, too reactive, or like the camera is glued to the actor. The problem is usually not “lack of smoothing” alone, but wrong camera grammar.

## Primary diagnosis from rejected fishing clip
Observed failure pattern:
- camera attempts to continuously re-center the moving character
- lens/target reacts too directly to walk cycles and object motion
- framing changes without a story reason
- movement feels like gameplay follow-camera rather than directed cinematography

For fast travel, contact and reveals, [adaptive action direction](24-action-direction.md) takes priority over the quiet shot examples below. Preserve purposeful large moves and remove only unintended jitter.

## Golden rules
1. **Shot first, tracking second.** Decide the shot type and story purpose before any motion.
2. **Hold stable compositions.** Let the subject move inside the frame; do not chase every step.
3. **Use motivated movement only.** Dolly, pan, tilt, crane, or orbit must reveal, follow, or emphasize something.
4. **Prefer cuts over nervous continuous correction.** If the composition changes meaningfully, cut to a new shot.
5. **Track the body/root or a staging anchor, not high-frequency limb/face motion.**
6. **Build in dead zones.** Small actor motion should not move the camera.
7. **Never use constant handheld jitter for family-friendly stylized comedy unless explicitly requested.**

## Camera behaviour requirements
- Maintain a stable look target for each shot: usually chest/sternum, button pedestal, dock midpoint, or interaction zone.
- If tracking is required, use a damped target and damped camera rig, not instantaneous `lookAt` to the live head position.
- Add a safe composition box: subject may drift within the box before the rig recenters.
- Use easing at shot starts/stops; no abrupt acceleration spikes unless for a deliberate gag.
- Keep movement restrained during quiet beats. Silent action can use the full camera path.
- A moving camera must improve readability of action, not reduce it.

## Recommended shot grammar for this style
- Establishing wide: static or slow dolly, 1.0–2.5 seconds
- Full-body action: lead the path, widen to frame contact and settle on the result
- Medium interaction: stable three-quarter angle, only slight push-in when emphasis increases
- Close-up reaction: short hold, minimal drift
- Insert/object close-up: hold for detail or ride a stable prop trajectory during an exchange
- Punchline reveal: cut or dolly-out / crane-out with clear payoff

## Rejected patterns
- unmotivated continuous recentering on gait or joint noise
- camera target parented directly to head with no damping
- camera rotation changing because feet or arms swing
- orbiting with no informational purpose
- simultaneous strong character motion + strong camera motion in a simple gag
- excessive FOV changes used as fake dynamism

## Implementation patterns
### Manifest-level shot contract
Each shot should include:
- `shot_type`
- `purpose`
- `camera.mode` (`locked`, `dolly`, `pan`, `tilt`, `follow-soft`, `action-track`, `reveal`, `orbit-deliberate`)
- `camera.anchor_target` (world point or named stage object)
- `camera.follow_subject` (optional root-level object only)
- `camera.dead_zone`
- `camera.damping`
- `camera.max_translation_per_second`
- `camera.max_rotation_deg_per_second`

### Three.js recommendations
- Use a camera rig object and a separate target rig.
- Interpolate with `MathUtils.damp` or exponential smoothing.
- Smooth the followed actor root before aiming.
- Avoid direct `camera.lookAt(actorHeadWorldPos)` every frame.
- For lookdev previews, render both: locked shot and follow-soft variant.

### Blender recommendations
- Prefer multiple discrete cameras or shot markers.
- Animate camera empties with Bezier handles and ease in/out.
- Aim at an empty placed in the action zone, not at live deforming geometry.
- If follow behaviour is needed, constrain to an empty driven by damped motion, not directly to the rig head bone.

## Acceptance checklist
The camera fails if any are true:
- viewers describe it as shaky, twitchy, game-like, or trying too hard to follow
- subject constantly stays center-framed because camera over-corrects
- the same action is harder to read than it would be with a static shot
- movement of limbs causes noticeable camera steering
- punchlines land weaker because the frame never settles

## Practical fix order
1. Freeze the camera and test readability.
2. Re-add only the minimal motion necessary.
3. Replace aggressive follow with soft follow or cut.
4. Verify on contact sheet and real-time playback.
5. Save before/after samples from identical timestamps.
