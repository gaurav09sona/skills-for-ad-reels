---
name: svg-blender-model
description: Create editable extruded Blender models and GLB exports from SVG logo artwork using Blender Python in background mode, with geometry validation and rendered previews.
---

# SVG to editable Blender and GLB

Use Blender's Python API through background command-line execution. Preserve the supplied SVG; import its native paths with Blender's bundled SVG importer. Use the reusable [scripts/svg_to_glb.py](scripts/svg_to_glb.py), copied into the task's outputs directory before tailoring settings. No MCP setup or computer use is needed.

The script supports any number of separate, non-overlapping, closed filled contours and keeps each imported object editable. It deliberately rejects compound paths with holes and open contours. For those inputs, adapt tessellation to honor holes/fill rules or outline strokes in a separate derived SVG; do not silently fill holes, omit parts, redraw contours, or alter the original. Inspect SVG transforms, groups, fills, strokes and path structure before running. Text must become vector outlines if the importer cannot preserve it.

## Defaults and execution

Unless the user supplies other settings, center the visible artwork excluding canvas whitespace, preserve its aspect ratio and component positions, and scale it to 4 Blender units tall. Use centered Solidify thickness 0.75, offset 0; Bevel width 0.055, four segments, profile 0.5, Angle limit 30 degrees, overlap clamping and hardened normals; then Weighted Normal. Use neutral light gray, metallic 0 and roughness 0.28. Keep Solidify and Bevel editable and retain the unmodified imported curves in a hidden reference collection. Settings are collected at the top of the copied script; per-part bevel overrides are supported.

Locate the installed Blender executable rather than assuming a particular version. Use work/ for logs and intermediate runs and outputs/ for deliverables. Example PowerShell command, substituting actual absolute paths:

```powershell
& '<Blender executable>' --background --factory-startup --python-exit-code 1 --python '<task outputs>/svg_to_glb.py' -- --svg '<input.svg>' --output-dir '<task outputs>' --name logo *> '<task work>/blender-build.log'
```

`--name` sets the output prefix. `--triangulate-part PATH_ID` is repeatable. Use it when a concave or nearly touching contour causes cap triangulation artifacts; it protects cap topology but can substantially clamp the effective bevel. Do not triangulate every cap automatically: unnecessary interior edges can limit rounding. The script samples imported Bezier handles directly, using one segment for straight spans and configurable resolution for curves; it does not trace a raster image. Keep geometry exactly planar before Solidify, avoiding unstable normals from skinny importer fill triangles.

## Validation and finishing

Export only evaluated model meshes with modifiers applied, normals and materials, +Y up and +Z front. Exclude cameras, lights, animations, unused UVs and compression; preview lighting stays separate. Reimport the GLB into a clean scene and check part count, closed connected solids, outward winding, centered thickness, orientation, silhouette and gaps. For topology checks, weld coincident positions in an analysis copy because glTF splits vertices at normal seams; do not mistake those seams for holes.

Inspect both front and angled PNGs before marking visual validation passed. Numerical checks do not prove absence of self-intersections or visible artifacts. The script records silhouette raster IoU and gap checks against the imported curve tessellation; this is a finite-resolution comparison, not exact analytic SVG equivalence. Investigate failed checks instead of relaxing assertions merely to pass. Keep a failed run in work/, repair and rerun, then report any unresolved limitation.

Inspect narrow bands, tips and near-touching notches. Reduce bevel widths on affected parts when permitted, preserving contours and gaps. Read `effective_bevel_depth_units` alongside the editable width setting: overlap clamping can make an apparently 0.055 bevel much smaller. Sharper edges are acceptable when the user permits them and they preserve the artwork. Report meaningful clamping or width deviations candidly.

The height setting applies to the imported outline before bevel. Rounded extreme tips may slightly reduce evaluated height; the exported bounds are reported in validation. The script recenters the evaluated visible model by translating all parts and comparison outlines equally. If an exact post-bevel height is required, adapt and verify that normalization explicitly.

Deliver `<name>-master.blend`, `<name>.glb`, `<name>-front.png`, `<name>-angled.png`, the exact executed `svg_to_glb.py`, and `validation.json`. Update the JSON visual-inspection status after viewing the final renders. Finish with links, triangle count, GLB size, and deviations or limitations. Preserve existing projects and outputs when the user requests a separate version.
