# Mechanical and prop rigs

## Trigger
Articulated vehicles, doors, weapons, cranes, or interactive props shear during rotation, wobble off-axis, clip through housings at travel limits, or drift out of a character's hands during pickups and reloads.

## Trap
Skinning rigid mechanical parts with smooth weights introduces subtle rubbery bend and unnecessary GPU skinning cost. Conversely, flattening or joining a GLB during export collapses named pivot nodes and breaks runtime articulation.

## Proven Mechanism
1. **Hierarchical pivot nodes over skinning:** Keep every rigid moving sub-assembly (wheels, steering knuckles, suspension arms, doors, slides, triggers, magazines, turret barrels) as a distinct named `Object3D` node parented to its mechanical datum with its local origin centered on the exact hinge/axle/slide axis and uniform `1.0` scale. Reserve skinning strictly for flexible components (hoses, cables, suspension boots, straps).
2. **Constraint & travel limits:** Author explicit single-axis rotational limits (hinges, steering locks, recoil pivots) or linear travel rails (slides, pistons, drawers) in local joint space. Drive coupled mechanisms (four-bar linkages, wheel spin from ground travel, steering toe/camber, suspension compression) deterministically from physical state rather than hand-keyed approximations.
3. **Prop-space handoff state machine:** For any character-to-prop interaction (pickup, holster, magazine swap, lever pull, door open), author named socket nodes on the prop and drive transitions across five explicit beats:
   - **Approach:** Blend IK target smoothly toward the socket's pre-contact offset.
   - **First contact:** Lock the full hand/effector frame (position + normal) into prop space.
   - **Load transfer:** Switch parent ownership (world ↔ prop ↔ hand socket) on one exact frame with zero world-transform discontinuity.
   - **Release:** Unlock constraint and inherit the prop's or hand's measured linear and angular velocity.
   - **Settle:** Critically damped spring (`j = v + ωu`, `u' = (u + j·dt)e^(-ωdt)`) back to rest with zero overshoot bounce unless physically intended.
4. **Pivot-safe GLB export:** Export with `gltf-transform optimize in.glb out.glb --flatten false --join false --prune false --compress meshopt` so every articulated node, socket marker, and animation channel survives compression intact.

## Hard Proof Gate
- Full-travel interference sweep (`min → mid → max` across every DOF simultaneously) in neutral clay: `0` self-intersections between moving parts and housings, `0` unintended detachment at sockets, and `0` non-uniform scale distortion.
- Handoff frame-strip check across `approach → contact → transfer → release → settle`: `0` single-frame world-space teleport on ownership transfer and `0` daylight gap at locked grip/mount sockets.
- Post-export `gltf-transform inspect` confirms every expected pivot/socket node name and animation channel exists after compression.

## Evidence
Parent-space socket locking with exact-frame ownership transfer and full-travel clay sweeps consistently catch off-axis hinge wobble, housing collisions at max steering/recoil deflection, and stripped pivot nodes that static rest-pose renders hide.
