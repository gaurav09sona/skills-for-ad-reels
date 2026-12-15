# FPS viewmodel rigs

## Trigger
First-person hands look plausible in one static frame, then collapse at the thumb web, candy-wrap at the forearm, drift off the prop, or obscure sightlines during camera transitions.

## Trap
Solving an arm to a wrist point alone leaves axial roll unconstrained, so the wrist hits zero numerical error while the visible palm floats clear of the prop. Pre-curling a closed bind pose or over-smoothing finger weights turns digits into soft rubber tubes that no normal map can rescue.

## Proven Mechanism
1. **Unified mode & dual-projection framing:** Bind `view: { game, model }` in `createCharacter` (`kiwami-studio/character`) and cycle `setMode` across `third-person`, `true-first-person`, and `fps-viewmodel` on one pose so only `fps-viewmodel` draws the separate foreground hand layer. The engine clones the rig and copies its ALS pose. Use `player.equip(equipment)` or the character block’s registered overlays. The foreground has its own depth, camera and light sync. Configure each `view.arms` field of view in radians.
2. **Open anatomical upper-body hierarchy:** Map `clavicle → upperarm → lowerarm → hand` with upper/lower twist branches and five articulated finger chains (`thumb_01` CMC anchored anatomically inside the palm → MCP → IP → tip; radial edge loops around the thumb-index web; non-circular oval finger sections with distinct palmar/dorsal planes). Keep `ik_hand_gun` in a separate IK hierarchy as a prop-space animation marker.
3. **Palm-frame IK & progressive twist:** Constrain a full palm frame (position **and** palm normal), solve elbow placement with a continuous pole vector, decompose swing and forearm twist, and distribute axial twist progressively along the twist chain (applying each increment once, never double-applied at the wrist). Measure each hand against its forearm in the calibrated rest frame on `player.viewmodel.model`. Keep wrist bend `≤ 18°`. Adjust the elbow or pose before changing weights.
4. **State composition & handoff beats:**
   - **Hip:** Plumb prop datum (`~0°` projected roll), keep rear geometry out of frame, and verify reticle convergence through both cameras at scene depth.
   - **ADS:** Center the virtual eye-relief marker after projection across both FOV endpoints and mid-blend while preserving the horizon.
   - **Low-ready sprint:** Drive arms and prop from one animated parent below the traversal cue region before solving contacts.
   - **Prop handoffs:** Track each hand independently in [reference-forensics](../../reference-forensics/SKILL.md), mark `approach → first contact → load transfer → release → settle`, hold contacts in prop space, and carry measured hand velocity across release.

## Hard Proof Gate
Capture fixed-tick neutral-clay strips through `Hip → ADS → Sprint → Hip` and handoff beats across desktop (`16:9`) and wide mobile (`~19.5:9`) aspect ratios. Verify:
- `0` daylight pixels in paired black/white backlit side crops at held palm/finger contacts and `0` deformed-triangle prop intersections.
- Calibrated wrist bend `≤ 18°`, triangle area stretch `≤ 2.2×`, crisp per-phalanx weight ownership, no collapsed thumb web, and unobstructed traversal view in sprint.
- Replay the same rig against a second prop size to confirm generalizable articulation rather than single-frame baking.

## Evidence
A wrist endpoint target scores `0 mm` error even when the hand rolls away from the surface; reprojecting the palm patch alongside a second knuckle landmark immediately exposes the missing rotation constraint. Backlit black/white GPU pairs and deformed-triangle intersection sweeps catch floating pads and inter-digit crossings that single-view screenshots and near-surface vertex checks miss.
