# Rounded characters in action

Keep each cast member recognizable at phone size. Compare front, three-quarter, profile and rear silhouettes, with hair, wardrobe and facial acting visible separately. Use the pool reference around 0:31–0:34 to study broad torso continuity, the clear V of raised arms, the shift from relaxed eyes to laughter, then a tighter object interaction. Use original faces, hair and costumes.

## Bowo and other fuller characters

- Use registry ID `bowo` for the established round-cheeked schoolboy. His `rounded_afro` has staggered curls and a lifted fringe. Keep the eyebrows free. Preserve the orange curls (#E95408), orange polo shirt (#FF751B) printed with chicken rice, a red oil palm fruit bunch and green fronds, dark trousers and cheeky resting attitude. Use the expression that fits the current line. During delight open the mouth and lift the cheeks, during panic widen and redirect the eyes, during sadness raise the inner brows and let the shoulders drop. Keep the face flat against the head with clean outlines and consistent catchlights.
- Remove body.shirtPrint when changing the costume. Start a distinct fuller character from a copy of this DNA with a new ID, proportions, hair, face, color scheme and role. The Blender builder uses `body.outfit = "full_shirt"` for a rounded, continuous shirt from shoulder to belly to hem. Start around shoulders 1.15–1.26, limbLength 0.90–1.04. For other clothes adapt the garment rings and drape to the role. Refit jacket edges, aprons, pockets, hems and accessories along the actual surface. Preserve the role and skin tone in the brief.
- Carry width through pelvis, thighs, sleeves and shoes. Keep the front plane rounded, with a mild taper at the waist and enough depth for side views. Avoid uniform scaling, a pasted-on belly sphere, disconnected hands, a neck buried in the chest or accents floating off clothing. Make the silhouette clear even in shadow. Use gentle fill under hair and chin, a controlled edge highlight and grounded contact shadows.
- Check shoulder continuity through overhead reach, both grips around the belly, elbows clear of the side seams and a visible gap where the arm crosses the silhouette. For a two-handed carry place the prop outside the belly first, then solve for the hands. For sitting plant the pelvis on the seat and rotate thighs from the hips. Check sole contact, seat compression and the shadow under each support. For a fast turn lead with the eyes and hips, settle the shirt a few frames later. Keep torso volume consistent through bends.
- Before final animation inspect an expressive face close-up, a side step, a crouch or seated pose and the widest reach at the target crop. Scrub shoulder, wrist, hip and knee silhouettes through the extremes. Verify head clearance under hair and controller or prop reach across all views. Fix the underlying rig or blocking when a pose breaks.

## Build

Run from the skill folder with new output paths. Use Blender in a fresh background process.

```text
python -B scripts/face_v5.py bowo.png --identity bowo --states neutral determined shocked laughing sad smug --look funky --tile 768
blender -b --factory-startup --python-exit-code 1 --python scripts/build_character_v5.py -- --identity bowo --atlas bowo.png --pose neutral --blend bowo.blend
```

For Three.js, export the neutral geometry via `--glb bowo.glb` and bind the matching atlas through the V5 adapter. Check the imported shoulder pivots, surface normals and UVs. Build expressive acting and contact keys for each shot. The preset supplies geometry and identity, not automatic pose correction.

