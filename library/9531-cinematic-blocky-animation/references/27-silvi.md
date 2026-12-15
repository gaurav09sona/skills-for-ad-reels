# Silvi and female character direction

Compare the model with the [four views](../assets/character-v5/silvi-views.jpg) and [expression sheet](../assets/character-v5/silvi-faces.jpg). Match proportions first, then choose costume, expression and accessories for the role.

## Shape and continuity

- Use a rounded square head with soft cheeks, a clear face opening, bold curved brows, flat eyes with catchlights and a graphic mouth. Keep the silhouette readable in profile. Place the eyelash at the outer corner of the wink. Show teeth and tongue on the big smile.
- In Blender at unit scale, soles touch 0, hip pivots sit at 1.682, shoulders at 2.818 and the head pivot at 3.49. Round the sleeve caps, taper the garment toward its hem, soften the wrist and ankle transitions and use substantial soles. Check the knee seam and continuous stripes with the leg bent.
- Give other girls and women their own identity, age, skin tone, hair or head covering, job-specific outfit and palette. Set body.silhouette to "silvi" in their DNA, including mixed age families. The full-body generator uses it automatically for CF-CH-G and CF-AD-F without an override. Preserve the requested build and any approved existing design. Keep head-only library tests separate from full-body costume checks.

## Silvi

Use identity silvi from assets/character-v5/registry.json. Keep the pink wrap, white headband, pink ear cups, gamepad badges, white drawstrings, striped sleeves, kangaroo pocket, white joggers and pink sneakers. Rotate the head, inner wrap, face and headphones together. The hood and cowl stay with the shoulders. Inspect the cup clearance and scarf opening at both extremes of a head turn. Check the badge at each profile, the rear hood over the back, and the ground shadow under both soles.

From the skill directory run the following in an empty background Blender process.

    blender -b --factory-startup --python-exit-code 1 --python scripts/build_character_v5.py -- --identity silvi --blend Silvi.blend

For a studio proof run the following with hero, views or faces as the last argument.

    blender -b --factory-startup --python-exit-code 1 --python scripts/silvi_studio.py -- ./silvi-proof hero

Key the integer Expression in Custom Properties on Head pivot. Use 0 wink, 1 big grin, 2 laughing, 3 gentle smile, 4 focused, 5 surprised, 6 sad. Time reactions to the beat and restore a listening pose after speech. Test that a single expression is visible at a time. Use the V5 face atlas with Silvi's DNA for blended dialogue and speech. Check placement in the hijab opening. Bind the atlas in the destination renderer when using GLB, since Blender drivers are local to the blend file.
