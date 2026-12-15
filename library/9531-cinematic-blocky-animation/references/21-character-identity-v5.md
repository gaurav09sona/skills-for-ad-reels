# V5 character identity and facial animation

Use this route when designing or revising a named character. The supplied illustration is a visual benchmark for readable designs. Its front rows demonstrate hair volume and profile, round versus angular eyes, pupil-to-white contrast, different brow constructions and graphic mouth shapes. Its expression panels combine features, head posture and accents. Create original characters, hair and artwork.

## Choose a stable identity

The [registry](../assets/character-v5/registry.json) contains editable starting identities. Copy one complete record into a project-local JSON and give it a stable ID. Validate it against the [Face DNA schema](../assets/character-v5/face-dna.schema.json) or with `check_identity` in `identity_v5.py`. Link that ID, source path, and revision in the character bible. Persist it across shots and outfits. Select variations intentionally. Neutral eyes, pupil silhouette, brow family, mouth contour, head geometry and wardrobe should remain distinct in a same-color lineup.

- [Hair IDs](../assets/character-v5/hair.json) route to reusable Blender scalp meshes, tapered sweeps, curls, braids, shaped spiky forms, tucked or hanging structures, and three scarf types. The head-local attachment faces −Y in Blender. It inherits the head pivot. Hairline, volume, dimensions and material use the actual head profile. Confirm contact at the roots, silhouette and brow clearance from front, profile, three-quarter and rear.
- [Face features and poses](../assets/character-v5/features.json) are independent. Neutral inherits Face DNA. Expressions can bend or override selected shapes and animate eyelids, pupil location and size, both brows, mouth outline, head pose, and optional accents. Use a hand gesture for facepalm in story action. The face preset supplies the facial and head reaction.
- Keep graphic features flush. In the Blender actor builder, one face UV region mixes flat alpha artwork into the skin shader on the actual mesh. The lit forehead, cheeks, teeth and eyes share the scene light. Brow tilt and mouth shape are animation inputs. Eye aim and blink are head-local and can be adjusted per eye.

## Funky graphic faces for story shots

Keep the features painted onto the rounded head. Choose an eye silhouette for each character before animating it. A tilted tall oval reads curious. An angular half-lid and sideways pupil read unimpressed. For Bowo, lift one chunky brow, let the other lid droop and pull one mouth corner into his familiar crooked smirk. Keep this asymmetry through the start of his reaction.

Frame the pupil in a dark iris and warm white sclera. Give both eyes one bright, slightly oval catchlight on the key side and a smaller, dimmer reflection opposite it. The atlas assumes an upper-left reflection. If a custom painted rig uses a different key, mirror the reflection offsets for both eyes together. Clip reflections inside the visible iris and eyelid. Hide them on a full blink. Avoid an emissive halo around the sclera.

Give the brows a filled dark silhouette with weight through the center. Animate height and slant independently on each side. Preserve a visible strip of skin above the eye in open poses. For a double take, shift the gaze toward the cue, lift one brow, then open the mouth into an O and shrink the pupils. For a sly reaction, narrow one lid and pull a single mouth corner up. In a broad laugh, use a strong open silhouette, one upper tooth band and a tongue accent. Hold the clearest silhouette long enough to read before easing out.

Use the same designs on custom CanvasTexture or Remotion actors. Review neutral, sideways glance, blink and peak reaction at delivery scale. Check that a catchlight stays visible at medium distance, disappears on closure, and follows the gaze without flicker. Inspect the mouth against the surrounding skin during dialogue.

## Generate and animate

From the skill directory, using Python with Pillow:

```powershell
python scripts/face_atlas.py path/to/doni.png --identity doni --look funky --states neutral happy laughing shocked crying --tile 768
blender -b --factory-startup --python scripts/build_character_v5.py -- --identity doni --atlas path/to/doni.png --blend path/to/Doni.blend --glb path/to/Doni.glb
```

Use an identity ID or a project-local JSON path. The atlas stores explicit UV rectangles and head poses. To assemble directly into a live shot, import `build_character` from `character_v5_blender.py`; it returns the actor root, head pivot and face texture node. For fixed reaction poses, keyframe a tile selection with stepped UV changes. For a blended transition, bake each sampled expression into a numbered RGBA PNG sequence, assign it to the returned face texture node as `SEQUENCE`, and apply the sampled head pose to the head pivot. Pack a still atlas. Keep or copy the sequence alongside the edit project when using animated art.

```python
from identity_v5 import identity, look_at, sample
from face_v5 import draw_face

doni = identity("doni")
keys = [(0, "neutral", 1), (14, "happy", 0.8), (23, "shocked", 1)]
pose = sample(keys, 19, gaze=look_at((0.2, -2, 0.1)),
              blinks=[(6, 2, (0, 1))], eyelids=(1, .92),
              pupil=1.1, brow_angle=(0, -8), brow_scale=(1.0, 1.05))
draw_face(768, doni, pose, look="funky").save("paint_0020.png")
```

Keys are increasing absolute, zero-based project frames. Each tuple is frame, expression ID and intensity from 0 to 1. Hold a pose by repeating it at the end of the hold. Separate anticipation, hit, hold and recovery. `sample` can apply brow height, angle, curvature, and horizontal scale independently, plus blink, gaze, pupil and mouth overrides. Eye target coordinates are head-local. Baked frames can be requested in any order. With face textures, add skin-linked VFX in image space, and use shot-space or world-space effects for marks that move off the head.

For Three.js, load the generated GLB and use the [V5 identity adapter](../assets/templates/threejs-starter/identity-v5.js) to bind a baked atlas or painted frame to the designated face material. Give the adapter sRGB skin color, the loaded atlas image and its JSON. The editable Blender export carries the native, lit decal shader. The GLB export carries neutral geometry and named attachment points for the browser adapter.

## Review before declaring an upgrade ready

- Render matched, labeled front and three-quarter hair views covering all requested styles. Add side and rear when tuning placement and distinctness. Use one head profile, matched wardrobe or no wardrobe, shared exposure and matched hair color.
- Compare at least 12 neutral identities on matching skin and with hair hidden. Look for differences in the shapes and placements of features, not only accessories. Show at least eight full characters in the library lineup across age, stature and garments.
- Show the 30 canonical expressions on one identity and repeat on at least two distinct identities. Compare at medium facial scale as well as close-up. Inspect the animation in playback for head motion, pupil anticipation, blink, transitions and stable facial attachment.
- Reject visible scalp holes or floating locks, detached or clipped features, shape relabeling without real variation, repeated cast templates, weak emotion reads, broken transitions, and degraded materials or camera. Write visual review findings before running `character_v5_gate.py`. For a normal story, review the cast, wardrobes and emotions actually used by that story, with the existing shot and look-development gates.
- Regenerate the library evidence with `python scripts/prepare_review_v5.py review` followed by `blender -b --factory-startup --python-exit-code 1 --python scripts/review_v5_blender.py -- review`. Encode the resulting motion sequence at the frame rate in `head-motion.json`.
