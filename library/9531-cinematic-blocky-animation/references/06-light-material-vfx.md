# Lighting, shading and effects
Use PBR-like material responses. Base colors in sRGB, roughness/metallic/normal as data textures; use correct color management per engine. Starting roughness ranges: skin .45–.65, cloth .7–.95, hair .28–.48, painted walls .65–.9, vinyl .22–.4, metal .2–.45 with metallic near 1, water .05–.2. These are artistic starting points, not exact reference values. Nonmetals metallic ~0. Bevel edges for highlights. Avoid excessive uniform specular and shadowless fill.

## Lighting
Day: warm directional key, cool sky fill, readable contact shadows, moderate saturation. Night: cool ambient with warm window/lamp motivated sources, rim on hero, face readable. Storm: overcast cold fill, reduced contrast in distance, occasional lightning with safe intensity (avoid rapid flashes). Pool: bright sun, reflections, blue-green caustic patterns and subtle water ripples. Golden hour: longer shadows and warm/cool balance. Use physically motivated key/fill/rim and AO/contact shadows (renderer-specific implementation). Color management: choose Blender AgX or supported alternative, or Three.js tone mapping, compare actual renders; do not assume same settings give identical appearance. Avoid crushed blacks, blown whites, clipped saturation, over-bloom, excessive DOF.

## VFX library specifications
| Effect | Lightweight approach | Complex option |
|---|---|---|
| rain | seeded line/particle instances, camera-facing drops | cached particles |
| water | animated mesh/normal texture, ring ripples, caustic projection | baked fluid sim |
| giant scale | root scale curve with ground pivot and camera reveal | rig deformation |
| reverse gravity | deterministic trajectories, rotation and floor-to-sky reveal | baked physics |
| jelly | damped vertex deformation or squash/stretch | lattice/soft-body baked |
| magic beam | transparent cone, emissive core, particles | volumetrics |
| tears/sweat | graphic or small translucent mesh | controlled particles |
| impact | dust, radial burst, brief camera impulse | cached sim |

Effects should not cover face or obscure cause/effect. Use seed and frame/time, bake physics at fixed step; avoid Math.random per render frame. Define start/end and trigger; inspect boundaries and continuity. Keep particle counts limited by real benchmarks. Use emissive material sparingly; bloom is not a substitute for lighting. Verify transparency ordering, water surface edges, alpha and compositing separately.
