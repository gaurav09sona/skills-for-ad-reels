---
name: cinematography
description: Translates script beats into cinematic shot lists, camera movements, lighting setups, and visual continuity rules for premium hardware commercials.
---

# Cinematography Skill (DDR Computación)

## Objective
Design broadcast-grade visual direction for every beat in `script.json`—defining camera framing, lens focal lengths, lighting mood, color palette, and motion continuity suited to high-tech gaming and hardware aesthetics.

## Responsibilities
- Assign shot types per beat (macro detail, hero 3/4 orbit, low-angle power shot, top-down desk flatlay, over-the-shoulder gameplay).
- Specify lighting design (dark-studio rim lighting, DDR Computación cyan/electric-blue and subtle warm/RGB edge accents, controlled specular highlights on matte black metal and tempered glass).
- Choreograph camera movement (dolly-in, smooth orbital push, whip-pan transition, locked macro rack-focus) so adjacent cuts flow naturally.
- Enforce 9:16 vertical safe framing (keeping hero hardware in the central 60% vertical band, clear of TikTok/Reels UI overlays).

## Strict Rules
- **Visual Continuity**: Lock a single lighting environment, surface material (e.g., matte carbon desk, dark brushed aluminum), and color temperature across all shots of the same ad.
- **Realism Over AI Slop**: Avoid generic neon-purple sci-fi clichés, floating disconnected parts, or impossible reflections. Ground hardware on believable desk/studio surfaces.
- **Zero Wasted Credits**: Produce a complete `shot_list.json` and validate shot-to-beat timing before generating a single keyframe or video clip.
- **Cloud-First Motion Planning**: Prefer clean, achievable camera moves that work reliably in free/cloud image-to-video or Remotion 2.5D parallax/Ken Burns pipelines without needing heavy local 3D renders.

## Inputs
- `script.json`
- `product_brief.json`
- `aspect_ratio` (`9:16` | `1:1` | `16:9`)
- Brand visual guidelines (DDR Computación dark-tech aesthetic)

## Structured Deliverables
Return `shot_list.json`:
```json
{
  "aspect_ratio": "9:16",
  "global_look": {
    "environment": "string",
    "lighting_key": "string",
    "color_palette": ["#hex"],
    "lens_profile": "35mm/85mm anamorphic or macro studio"
  },
  "shots": [
    {
      "shot_id": "S01",
      "beat_index": 1,
      "duration_sec": 2.8,
      "shot_type": "macro | hero_3_4 | desk_wide | ots_setup | packshot",
      "camera_movement": "slow_push_in | orbit_right | whip_pan | static_rack_focus",
      "lighting_notes": "string",
      "subject_placement": "center_safe_zone",
      "transition_out": "hard_cut | match_cut | whip_blur | glitch_flash"
    }
  ]
}
```
