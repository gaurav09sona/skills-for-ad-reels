---
name: blender-film-blocking
title: Block 3D sets, stand-ins, and camera kinematics in Blender for product films
description: "Block sets, clay/CAD stand-ins, focal lengths, and deterministic camera kinematics in Blender (via headless bpy or Blender MCP) to establish exact shot framing and beat timing before final rendering or video generation. Use when directing 3D product demo shots, pre-visualizing camera moves, or preparing VPG motion plates."
status: stable
contract-exempt: "3D-cinematography recipe skill — guides Blender scene blocking, color management, and camera beat timing"
when_to_load:
  - Pre-visualizing 3D camera moves, focal lengths, and set blocking in Blender for a product film
  - Ensuring Blender color management preserves DESIGN.md brand colors on UI/product plates
applies-to: Blender pre-viz, 3D camera blocking, clay/CAD product shots, VPG motion scenes
done_when:
  - Every shot specifies focal length (mm), frame range, easing curve, and subject safe-frame margins
  - Blender color management is explicitly set (Standard view transform when exact hex brand UI colors must be preserved; AgX/Filmic for photoreal clay lighting)
  - Blocking frames align to the beat sheet's exact timestamps before expensive final renders
---

# Blender Film Blocking

**TL;DR:** Lock camera focal length, motion curves, and frame-accurate beat timing on lightweight clay/CAD stand-ins in Blender first — and set `Standard` view transform whenever exact `DESIGN.md` brand colors appear on screen.

## When to use

- Pre-visualizing 3D product reveals, hardware/spatial tours, or camera choreography for `film-director` / `motion-3d-artist`.

## Steps

1. **Start from the beat sheet**: map each shot's duration (in frames at `24` or `30` fps), entry/exit cut continuity, and caption safe zone.
2. **Model clay/CAD stand-ins at real-world scale** (`1 unit = 1 meter`) with clean bevels and grounded contact shadows.
3. **Choose explicit color management**:
   - Exact UI/brand hex fidelity required → `scene.view_settings.view_transform = 'Standard'`.
   - Studio clay / physical lighting study → `AgX` or `Filmic`.
4. **Render fast playblast keyframes** (start, mid, end frame of each shot) and verify composition before final rendering.

## Watch-outs

- **Spline overshoot on camera keyframes** causes seasick drift at cut points; inspect graph-editor tangents.
- **AgX/Filmic desaturating brand UI screens** into washed-out gray/pink.

## See also

- `ai-3d-workflow-designer` · `remotion` · `whiteboard-storyboard` · Agent: [`motion-3d-artist`](../../../03_Agents-and-Skills/Agents/motion-3d-artist.agent.md)
