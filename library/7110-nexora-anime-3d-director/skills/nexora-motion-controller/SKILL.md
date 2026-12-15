---
name: nexora-motion-controller
description: Author anime action, combat choreography, body/facial performance, motion capture retargeting, VRM/VRMA and cinematic camera behavior.
---
# NEXORA Motion Controller v1.9.0

- Write shot-level choreography with anticipation, action, impact, follow-through, recovery and settle phases.
- Every attack declares attacker, target, trajectory, strike/contact time, defender response and recovery. Validate collision spacing, contact pose, screen direction and reactions.
- Prefer supplied VRM/VRMA assets; inspect available bones, clips, expression names and spring-bone settings before binding controls.
- For reference footage, use `scripts/mocap_extract.py` and `scripts/mocap_retarget.py` when MediaPipe is installed. This is approximate retargeting and requires cleanup for feet, hands, face, occlusion and contact.
- Use `web/motion.js`, `web/cinematic-camera.js` and `web/phoneme-viseme.js` for deterministic action curves, camera motion and speaker-owned facial/viseme control.
- Avoid frozen idle shots: add breathing, blink, gaze shifts, secondary motion and motivated camera drift. Keep deterministic reset per frame for reproducible rendering.
- Validate frame timings, shot boundaries, joint limits, contact, foot sliding, camera clipping, freeze/black spans and continuity before delivery.
