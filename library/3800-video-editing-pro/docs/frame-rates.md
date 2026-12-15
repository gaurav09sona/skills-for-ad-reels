# Frame rates: conform policy

A frame-rate mismatch between a source and the project shows up as repeated or skipped frames at a regular
interval: motion stutters ("laggy"), even when every frame is sharp. Decide per project, before editing.

| source vs project | what happens without a decision | policy |
|---|---|---|
| equal (60 / 60) | nothing | - |
| within 1 % (59.94 / 60, 29.97 / 30, 23.976 / 24) | 1 repeated frame every ~17 s | **`conform: "speed"` (automatic)**: the clip is retimed by 0.1 % so every source frame becomes one output frame. Inaudible / invisible |
| odd capture rate below the project (55 -> 60, 50 -> 60, 48 -> 60) | a repeated frame every 6-12 frames: judder | **keep the source rate**: `project.fps` = the capture rate (55 fps uploads fine to YouTube; platforms play it) - or `conform: "speed"` (+9 % for 55 -> 60: only for footage without sync sound, and never in a 1x-gameplay montage) - or `interpolate: "mci"` (warping on HUD/edges) - or `conform: "cadence"` to accept it knowingly |
| integer multiple above (120 / 240 -> 60) | every 2nd / 4th frame: smooth | fine; slow motion via `speedRamp` / `velocity` down to project / capture |
| non-integer above (144 -> 60, 90 -> 60) | uneven frame dropping: judder | a project fps that divides the capture (144 -> 72 / 48, 90 -> 45 / 30), or `conform: "blend"` (frame blending) |

`conform` is an event key or `project.conform`: `auto` (default: speed-conform within 1 %, warn otherwise),
`speed`, `cadence`, `blend`, `interpolate`. The builder warns with the exact numbers for every mismatched event.

Mixed sources: pick the rate of the footage that matters most (the gameplay), conform the rest. Never mix 60 fps
gameplay with repeated-frame 30 fps clips in a 60 fps montage.

**QC**: `qc.py --motion` (set by `render.qc.motion: true`) fails when fewer than 80 % of the frames are unique (fake
60 fps) and when single repeated frames appear at a regular spacing (`cadence`: an fps conversion such as 55 -> 60),
which a unique-frame ratio alone does not catch.

## Intake: the REAL frame rate

`python scripts/vep.py probe clip.mp4` prints nominal (`r_frame_rate`), average and counted fps, the unique-image
rate over 10 s and the frame-interval histogram. Game recorders often say 55 or 60 while holding ~27 real images
per second (VFR / half-rate capture): plan with the real rate (no slow motion; 60 fps only by repeating or
interpolating). `probe.py conform clip.mp4 -o c60.mp4 --fps 60 --mode nearest|even|keep`:
`nearest` keeps timing (uneven repeats when the rates do not divide), `even` gives a constant cadence by retiming
(not for 1x gameplay), `keep` = constant-rate copy at the real rate (deliver at it).

Integer ratios (30 -> 60, 24 -> 48) are an **even** cadence (each frame shown twice): fine for B-roll, the builder
says so instead of warning about judder. Velocity tools per capture rate: 240/120 fps = real slow motion down to
0.25/0.5x; 60 fps = 1x only (slow-mo needs interpolation); <= 30 fps = no slow motion - use hit-stops (a `freeze` of
0.1-0.4 s with flash/RGB/zoom) for the velocity feel.
