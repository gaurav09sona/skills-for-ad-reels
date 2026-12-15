# Rendering routes and tool adaptation

## Capability discovery

Inspect actual connected tools and their schemas before assuming an integration. For local software, check executable availability and version. Read current primary documentation for version-specific behavior or parameters.

Record capabilities as verified, unavailable, unknown, or not needed. An advertised model capability does not prove the current account or tool exposes it.

Check inputs, maximum and permitted clip durations, reference-image support, start/end-frame support, camera or pose controls, supported output sizes, frame rates, native audio, background removal, transparency, export format, and asynchronous-job handling only when relevant to the chosen project.

Record supported values instead of guessing. Leave irrelevant fields unspecified. Preserve the actual model/version and settings used in each take's provenance.

## Generative video

Use visual references that clearly establish identity, costume, proportions, palette, and key props. Keep a separate location reference where the tool can use it without confusing the character reference.

Choose a start image that already supports the intended composition and pose. Ask the video model to animate a coherent action instead of repairing numerous still-image mistakes while also staging complex motion.

Break action into visible beats. For example, specify an initial pose, a reach, contact with a known object, a change in expression, and a stable end pose. Remove contradictory camera directions and redundant style language.

Use first/last-frame or multi-reference controls only when exposed by the actual tool. Do not turn unsupported features into imaginary JSON parameters.

Treat seeds as reproducibility aids where supported, not as a character lock. Evaluate each take for identity and continuity even when settings match a previous shot.

Keep duration within verified generation options. If the tool returns only a longer standard duration, preserve it and choose a deliberate editorial interval. If it returns less than required, repair or change the plan; do not claim the missing frames exist.

When extending a clip, inspect the join and later performance. An extension can drift in character, costume, environment, or motion. Record the dependency on the earlier take.

## 2D production

Choose among drawn frame animation, cutout rigs, vector rigs, skeletal animation, and compositing based on art and performance requirements.

Preserve clean source layers, pivots, masks, rig controls, palette, model sheets, and exposure timing. Do not assume a flattened reference image is a ready-to-animate rig.

Block key poses first, check silhouette and acting, then add breakdowns, in-betweens, facial motion, secondary motion, and cleanup appropriate to the style.

For animation on twos or intentional pose holds, keep the delivery rate and exposure pattern separate. A film delivered at 24 fps can intentionally hold a drawing across multiple frames.

Verify layer order and intersections at important contacts. Check hands gripping objects, foot plants, hair/costume overlap, and shadow behavior through the full motion.

## 3D production

Use existing assets or create suitable geometry, topology, materials, rigs, and controls when available tools and scope support it. Do not describe a 2D reference sheet as a finished 3D asset.

Keep consistent scene units, object scale, character rigs, camera conventions, frame rate, color handling, and lighting references. Version reusable assets separately from shot animation.

Block body performance and camera first, then refine arcs, contact, weight shifts, facial performance, and secondary motion. Inspect foot sliding, penetrations, grip changes, and extreme poses.

Bake or preserve simulations with reproducible inputs when they affect the shot. Record caches and dependencies needed for rerendering.

Render low-cost previews to resolve staging and timing. For final passes, save actual frame range, resolution, render settings, project files, textures, and outputs. Check the completed frame sequence for missing frames before encoding.

Use the installed software's documented API. Read current official documentation when a script relies on version-specific names, properties, or render behavior.

## Compositing and hybrid production

Separate backgrounds, characters, effects, text, and overlays when this improves control. Record alpha handling, masks, color assumptions, depth or camera information, and compositing order.

Use reliable layout and compositing tools for exact text, logos, and captions. Verify placement and spelling instead of relying on generative rendering to reproduce them exactly.

For a hybrid scene, choose which system owns each layer and the camera. Match perspective, lighting, grain, sharpness, motion blur, and color so the layers read as one shot.

Identify the actual style of motion in the deliverable. A parallax illustration, motion comic, or animated title can be a valid finished video when requested, but it does not imply fully animated character acting.

## Long-form execution

Partition production into stable sequences and scenes. Maintain a shot inventory with dependencies, selected takes, defects, and remaining work.

Batch shots that share characters or sets when it saves setup, but review them in story order. Reuse verified assets and rigs; do not regenerate a character independently for every scene.

Checkpoint actual outputs and tool/job identifiers. Before resuming, verify that files still exist and inputs remain current. Reopen an existing asynchronous job before creating another.

At sequence boundaries, compare character scale, palette, costume, lighting, acting choices, and audio treatment. Review the assembled sequence to catch continuity errors invisible in isolated clips.

Escalate only concrete unresolved decisions: unavailable tools, a missing asset, a requirement beyond verified limits, or additional cost beyond authorization. Continue useful production work that is already authorized.
