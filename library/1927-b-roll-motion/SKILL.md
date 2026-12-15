---
name: b-roll-motion
description: "Use when choosing or placing B-roll in any selects, stringout or cut, including one built without selects: pans, pushes, tilts, reveals, drone and gimbal shots."
---
# B-roll Motion

Use when choosing or placing B-roll in any selects, stringout or cut, including one built without selects: pans, pushes, tilts, reveals, drone and gimbal shots.

Camera movement decides whether most B-roll is usable, and still frames cannot show it. Before placing moving B-roll, run motionSelects on every B-roll clip you might use and cut from its candidates: a pan, push, tilt or reveal that is smooth and complete, inside the source range the model found. Existing selects that already record a motion check count.

Motion Selects is slow the first time. Each new clip is prepared on this desktop before the model runs, so a batch takes minutes, not seconds; clips already prepared return quickly. Plan for that time instead of skipping the check:

- Start early. As soon as you know which clips are B-roll, start motionSelects with background true, in small batches (for example one per scene or folder) so the first results arrive while the rest still run.
- Meanwhile do the work that does not depend on it: the A-roll spine, sync, labels, music.
- When the B-roll pass needs the results, call waitForBackgroundTasks with those task IDs. If that call times out, the tasks keep running: do other work and call it again. When nothing else can move forward, call motionSelects without background and let it finish before you continue.
- Place moving B-roll from the candidates, and review them on frames or a render; the model proposes candidates, not final choices. Candidate seconds are on the clip's own clock, the same one runScript in and out points use, so pass them as they are.
- Never set in-points by a fixed share of a clip's length, such as a fifth of the way in. Clips start with the camera settling; a formula lands on that, not on the move. Take the range from a candidate, or from frames you looked at.

Shake Detection (ponder_motion shake) is quick and local. Use it for a fast first read, or for a clip where Motion Selects failed, and say so. Low shake alone does not make a good moving shot: a static shot also scores smooth. Static B-roll, such as a locked-off detail, needs no motion check.

Do not deliver an edit whose moving B-roll was never checked because the check took time. If some clips could not be checked, name them and the reason in your report. Motion Selects is trained on real-estate footage; on other footage, treat its candidates as suggestions and confirm them on frames.
