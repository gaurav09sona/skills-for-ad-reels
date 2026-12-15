# Update to V3
V3 adds two major corrections requested by user review of a 7-second fishing clip:
1. cinematic camera language: avoid aggressive subject-chasing, add stable framing rules, and require motivated movement
2. shape fidelity: push hero/object forms closer to the approved rounded blocky sample quality rather than settling for colorful prototypes

## New files
- references/16-cinematic-camera-rescue-v3.md
- references/17-shape-fidelity-v3.md
- scripts/camera_language_gate.py
- scripts/test_camera_language_gate.py
- assets/presets/look-presets-v3.json

## Important workflow change
Before polishing or rendering a full animation, create before/after previews from the same timestamps and verify:
- camera no longer feels shaky or over-reactive
- subject remains readable with stable composition
- hero/object silhouette no longer reads as a plain box prototype
