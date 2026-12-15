---
name: capcut-color-isolation-and-halation
description: Apply cinematic Color Isolation (keep 1 accent color saturated while desaturating the background) and Film Halation (warm highlight bloom + subtle vignette + contrast, Blinding Lights style).
---

# CapCut Color Isolation & Cinematic Halation

## When to Use
- **Color Isolation (`capcut_color_isolation`)**: Use on sports highlights (isolate a team jersey like red/yellow/blue), product showcases, dramatic intros, or music videos where ONE subject color should pop against a black-and-white scene.
- **Cinematic Halation (`capcut_add_halation`)**: Use on night shots, neon lights, backlit silhouettes, car/stadium floodlights, or high-contrast cinematic vlogs where bright highlights should bloom warmly like 35mm film.
- **Avoid**: Do NOT stack Color Isolation on every clip in a long talking-head video (save it for hooks, transitions, or climax shots), and do NOT apply Halation to flat, low-contrast daylight office footage.

## Workflow
1. **Color Isolation**:
   - Inspect a frame first (`capcut_view_frames`) to confirm the target subject's dominant hex color (e.g., `#FF1E1E` for red, `#FFD700` for yellow, `#1E90FF` for blue).
   - Call `capcut_color_isolation(draft, segmentId, color: "#FF1E1E", similarity: 0.25, blend: 0.1)`.
   - Pair with a subtle `capcut_add_camera_move(move: "slow_push")` to heighten the drama.
2. **Cinematic Halation**:
   - Call `capcut_add_halation(draft, segmentId, strength: 0.45, blurSigma: 18, vignette: 0.28, contrast: 1.06)`.
   - For subtle vlog polish, lower `strength: 0.25, vignette: 0.15`; for bold *Blinding Lights* night looks, raise `strength: 0.6, blurSigma: 22`.
