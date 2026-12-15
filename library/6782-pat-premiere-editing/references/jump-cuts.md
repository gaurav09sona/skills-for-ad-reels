# Static talking-head jump cuts

Pat requests a subtle 105% (sometimes 110%) punch-in using an adjustment layer with the Transform effect. Match the pupil midpoint height across the hard cut, retain headroom, and compensate with Transform Position Y. This is not the future animated push-in capability.

## Build an adjustment layer from scratch

1. Activate the destination sequence so its dimensions and frame rate are known. Focus its Project panel/bin. Use the Project panel **New Item → Adjustment Layer** item; in Pat’s setup, **Cmd+Y** was the verified shortcut with Project focused. Confirm the creation dialog matches sequence width, height, frame rate and pixel aspect, then accept it.
2. Drag the newly created Adjustment Layer asset from the bin to an available video track above the talking head (for example V2 above V1). Place its start at the intended cut. Trim its end to the intended shot boundary. With the layer selected, Speed/Duration (Cmd+R in the tested setup) can enter an exact duration; leave Ripple Edit off for this overlay. Check start/end timecodes after trimming.
3. Open **Window → Effects** (Shift+7 in the tested setup), search `Transform`, and choose the actual **Video Effects → Transform → Transform** result. Drag that effect onto the adjustment layer, not the underlying video. Do not select a similarly named preset or transition.
4. Select the adjustment in the timeline. Open **Window → Effect Controls**, then expand the added **Transform** effect. Built-in Motion and the added Transform are separate groups. Collapse Motion or scroll as needed to reach the intended controls. Enable Uniform Scale; enter values by selecting the numeric field, typing, and committing with Return. Verify readback.
5. For a static punch-in, leave Transform animation off and start around Scale 105%. Compare the frames on both sides of the cut. Adjust Transform Position vertically until pupil height matches, keeping headroom and full-frame coverage. Inspect any pre-existing Motion crop first because scales compound. The demonstration values below belong to that footage.
6. For an animated push, continue with [push-ins.md](push-ins.md#native-premiere-procedure): eye-line pivot, two Scale keyframes, easing, hold, and boundary verification. Keep text on a track above the adjustment if it should remain a constant size. Keep a B-roll cutaway above any adjustment that should affect only the talking head, or end the adjustment before the cutaway.

The Project New Item menu exposed Adjustment Layer; the successful creation demonstration used Cmd+Y. Treat shortcuts as local mappings and named controls as portable locators. No existing adjustment-layer asset is required.

## Demonstration, 2026-09-11

Duplicated `ASHER TEST - DO NOT EDIT` into `ASHER PRACTICE - 0.3 JUMP CUTS`. Source test sequence was not edited. Isolated talking-head portions of `0.3 - 2026-09-10 14-36-04.mp4`, retaining linked audio timing; practice duration 00:00:17:28 at 60 fps, 3840×2160. Merely filtering for 0.3 was insufficient: that recording also contains screen-share sections, so inspect its picture.

Added an adjustment layer on V2 from 00:00:02:38 to 00:00:04:13 exclusive (duration 00:00:01:35), exactly covering the second V1 shot. Applied the actual Video Effects > Transform > Transform effect, not a similarly named preset or transition. Transform Uniform Scale on, Scale 105.0, Anchor Point 1920,1080, Position 1920,1108. Animation stopwatches remained off. No dissolve.

Incoming V1 Motion Scale was already 121%, while outgoing was 100%. The inherited 121% plus new adjustment cropped the head. On this practice clip only, changed incoming Motion Scale to 100% before applying the intended 105% composite. Do not assume all clips start at 100% or reset production crops without considering the intended edit.

Visually compared adjacent Program frames 00:00:02:37 and 00:00:02:38 at Fit in the enlarged monitor. Picture rectangle approximately x176–1226, y64–655 in the 1401×768 screenshot. Pupil midpoint was approximately y200 outgoing and y199 incoming; visual estimate, about 1–2 screenshot pixels of residual, not automated landmark precision. Headroom remained roughly 30–35 display pixels; no exposed picture border observed. Existing cyan guide was y190, above pupil midpoint; an attempted guide drag did not move it, so do not claim the guide was aligned. No rendered export or playback verification claimed. Final values read back in Effect Controls and project saved. Pat approval pending.

## Native controls that worked

- Focus Project panel before Cmd+Y (this installation's Adjustment Layer shortcut). Confirm its dialog inherits sequence dimensions, frame rate, and square pixels. Drag the new asset to a video track above the target shot.
- Select target shot and Cmd+R to read its exact Speed/Duration; cancel. Select adjustment and Cmd+R to enter that duration with Ripple Edit off. Re-observe the full layout after closing dialogs before using coordinates.
- Shift+7 opens Effects. Search Transform, scroll to actual Video Effects result, drag onto the adjustment. Read back the effect in Effect Controls.
- Effect Controls Motion disclosure is a small target; clicking slightly inside the arrow worked when edge clicks did not. Collapse Motion/scroll to expose Transform. Numeric values can be double-clicked, Cmd+A, typed, and committed with Return. Verify the resulting value before further actions.
- Double-clicking a panel tab toggles maximization, sometimes requiring a separate focus click. After any toggle, observe again. Pat wants timeline visible during the demo: restore it immediately after detailed image inspection, verify, and leave it visible. Do not report timeline view while Program is maximized.

## Reuse

Check outgoing and incoming base crops first. Measure eyes from the actual composite, excluding monitor UI and letterboxing. For equal source poses, a centered 5% scale shifts eyes upward by 0.05 × (anchorY − eyeY); add that amount to Position Y. Different poses require comparing both boundary frames and adjusting visually. The tested Y1108 belongs to this shot, not every talking-head cut. Check borders and headroom after correcting. Record exact timecodes, parameters, verification limits, and Pat approval before advancing.
