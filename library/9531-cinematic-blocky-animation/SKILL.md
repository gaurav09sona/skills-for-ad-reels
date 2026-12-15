---
name: cinematic-blocky-animation
description: Build, render, or polish original cinematic or fast-action blocky 3D stories with adaptive camera tracking, object choreography, match cuts and rounded characters including Silvi, Adit, Bowo and fuller builds. Use for expressive flat face decals, Face DNA, modular 3D hair, stylized character animation, directed camera and scene transitions, lighting and glow, and synchronized SFX in Blender, Three.js, or a Blender/Remotion workflow.
---
# Cinematic Blocky Animation V5.3

Create original characters, sets and motion in the visual language of stylized blocky shorts. Use specific visual findings from the brief or references to drive choices. If asked for a video, deliver a verified playable export and editable source where the environment supports it.

## Character proportions

For girls and women, start with [Silvi's proportions and wardrobe construction](references/27-silvi.md). Apply that silhouette to new female roles with their own identity and costume. Use the pink gaming outfit for Silvi. For Adit, Bowo and other characters use [the Adit joint grid and proportions](references/26-adit-ratios.md). Preserve existing approved designs. Compare the cast at a shared ground plane before animating. Follow these profiles across Blender, Three.js and Remotion.

## Choose the workflow

- Use Blender for sculpted hair, controlled materials, hands-on staging and render passes. Use Blender MCP for inspecting or directing connected scenes, or Blender CLI to generate and render reproducibly. Use Three.js for a deliberately web-native render. Add Remotion when the project benefits from frame-accurate assembly, captions or editorial overlays. Read [hybrid handoff](references/09-threejs-hybrid.md) when using both. Keep world-interacting VFX with the 3D render or give the compositor matching depth and mattes.
- Use the user's constraints on duration, framing, style, narration and engine. For an unspecified full short, defaults are original family-friendly comedy, 1080 × 1920 at 30 fps, 25–45 seconds, SFX and no dialogue. For a sample, choose a compact slice that proves the requested action or look. Review supplied clips at their native aspect ratio and check the intended delivery crop separately.
- For visual matching or a rejected render, start with [reference findings](references/00-reference-findings.md) and the [reference-driven polish guide](references/20-reference-polish-v4.md). Review the existing scene, timeline, materials and actual output first. Reproduce the affected frame ranges and compare before/after at matching times, camera and exposure where applicable.

When the brief or narration invites the viewer to act (follow, comment, tag, share, or similar), create a floating, rounded 2D neon hologram. Keep the artwork, glow and pop motion in the image plane. Only the tilt or flip uses 3D rotation. Track a subject or set landmark and follow [hologram CTA choreography](references/22-floating-cta.md) for staging and timing.

## Story animation defaults

For every story production or revision, apply [performance, set detail, lighting and sound by beat](references/23-story-beat-direction.md) to the shots in scope. Use the existing shot timeline to direct each spoken line, its listener reaction, the physical action and its synchronized sound. Author varied one-shot gestures, detailed location-specific surfaces, and lighting and shadows motivated by the setting. Give visible active light sources a readable glow. With supplied voice-over, build and mix original or cleared Foley and effects around the recording unless the user explicitly requests another audio treatment.

### Action and character direction

Read [adaptive action direction](references/24-action-direction.md) for travel, physical comedy, prop exchanges, sports, competition, fast reveals and requests for dynamic action. Switch per beat between quiet staging, tracking and bursts even without dialogue. This overrides quiet-camera defaults during action. Block the actor and object path first, then anticipate the destination, frame contact and transfer focus to the consequence. Vary velocity, staging, transition and sound by cause. Use `scripts/action_camera.py` to bake a safe moving composition from sampled world bounds when helpful.

Read [rounded characters in action](references/25-full-figure.md) for new or revised cast and always for full builds. For Bowo use `--identity bowo`, `rounded_afro`, bright orange curls and a tangerine `full_shirt` with the `nasi_sawit` print and expressive face atlas unless the brief specifies changes. Check shape, clothing contact, shoulder continuity, planted feet, clear eyes and body language at extreme poses in motion. Retain the existing cast identities on unrelated revisions.

## Production and review

1. Storyboard the action, reaction and payoff. Use [story and audio](references/03-story-shot-audio.md) and [cinematic camera](references/16-cinematic-camera-rescue-v3.md). Record the purpose, scale, anchor and mode of each shot. Name the visual or audio bridge at each major location change. Inspect cuts in moving playback plus a few frames on either side.
2. For character work, start with [V5 character identity and facial animation](references/21-character-identity-v5.md). Keep Silvi’s built-in graphic expressions for silent poses. Use the funky face look for dialogue and new story renders in Blender, Three.js and Remotion. Generate the atlas with `--look funky` or bake frames with `draw_face(..., look="funky")`. For custom character renderers, implement the same eye reflections, graphic brows and mouth poses from the face guide. Use the registry and schema to version each identity; generate Blender actors with modular head-local hair and face decals. Preserve identity across outfits and edits. Use independent pose and expression controls, and bake blended reactions by absolute frame when visible. Use [character families](references/18-character-diversity-v4.md) for variety within the V5.3 profiles. For a library change, run the full V5 visual suite and evidence gate. For a story, review the cast and reactions that appear in its actual shots.
3. Before a new full render or visual rescue, apply [V2 look development](references/15-lookdev-rescue-v2.md) and start from [V2 presets](assets/presets/look-presets-v2.json) where appropriate. Make actual front, three-quarter, native facial close-up, scene-wide and scene-medium renders. Review surface highlights, shadow contact, silhouette, and separation at the delivery crop. Compare tone mapping/exposure at the same pose. Capture FX off/on at fixed exposure when glow or atmosphere is important.
4. Render a short moving review of the hardest action and important cuts before committing to the final sequence. Review mute first, then with audio. Judge frame timing as well as image appeal. Inspect contact with hands, feet and props, face transitions, continuity at the cut, and the audible hit against visible contact. Use [sound and delivery](references/11-audio-render-delivery.md) and [quality gates](references/10-quality-gates.md).
5. Validate existing project metadata with `scripts/validate_project.py project.json --check-files`, camera metadata with `scripts/camera_language_gate.py project.json`, and the look-development evidence with `scripts/lookdev_gate.py lookdev-review.json`. Use `scripts/character_diversity_gate.py lineup.json` for a library lineup or add `--project-cast` for the characters in one story. Check the rendered evidence yourself before setting a pass. Iterate on blocking visual or timing issues before final render.
6. Render the complete sequence and verify dimensions, frame count, audio tracks, duration and decode. Deliver the export and relevant source and review evidence.

## Targeted resources

- Geometry, sets and look: [art direction](references/01-art-direction.md), [rig and pivots](references/04-characters-rigging.md), [world construction](references/05-environment-assets.md), [lighting and effects](references/06-light-material-vfx.md).
- Implementation and interchange: [animation curves](references/07-animation-camera.md), [Blender pipeline](references/08-blender-pipeline.md), [frame and manifest contract](references/12-scene-contract.md). Run `scripts/check_environment.py` for local executable discovery and a real smoke render for runtime viability.
