# V2 override
The eight blocking lookdev checks in `15-lookdev-rescue-v2.md` must pass first; no average score can override them.

# Quality gates and scorecard
Run technical checks plus human/vision review. Score each item 0=absent/fails, 1=partial, 2=passes on actual evidence, N/A only with justification. Target ≥90% of applicable points, with zero blocking defects. Score is a production heuristic, not a measured similarity score. Record evidence path/frame for each; if not inspected mark unverified rather than 2.

| Domain | Required checks |
|---|---|
| Character (5) | rounded blocky geometry not plain cubes; sculpted 3D hair/highlights or approved headwear; varied facial expressions; clothes/accessories appropriate; continuity between scenes |
| Environment (5) | layered foreground/midground/background; detailed modular buildings/props; variation of form/color/scale/material; no empty world (unless deliberate story); reusable consistent assets |
| Rendering (6) | full material shading; contact shadow and AO or equivalent; lighting appropriate to mood; rich non-monotonous palette; material-specific highlights/reflections; integrated VFX |
| Animation & camera (6) | anticipation/follow-through; expressions synchronized; no obvious clipping/detached limbs; meaningful shot variety; purposeful camera; clear comedy timing |
| Story & audio (6) | mute-comprehensible story; opening hook; cause/effect; escalating conflict; synchronized SFX if audio requested; strong ending/punchline |

Blocking defects: broken output/decode; wrong fps/resolution/duration; missing key assets; unstable identity; major camera clipping; unreadable face or critical action; severe animation discontinuity; audio absent when required; unlicensed assets or misleading claims. Do not pass because schema passes. Review initial frame, midpoint, end, every cut, contact frame, reaction and effect onset. Watch real-time preview if possible; sample frames alone cannot verify timing or audio. Inspect contact sheet and actual frame size. Export QA report including tool versions, scores, blockers, assumptions, actual tests, untested items, and output metadata. When no visual access report limitation.
