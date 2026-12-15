# Transitions

## What matters
A transition tells the viewer what kind of jump is happening. Keeping one family per type of jump keeps the edit readable even at high speed.

## Rules
- One family per type of jump: light leak to leave the face or come back to it, glitch between two screens of the same demo.
- Full-frame wipe or cut-out to enter a new idea segment (counter-example, sponsor), in the color of the incoming segment.
- Between two sections of a long video, a glowing blur flash (white-blue, 3 to 4 frames); inside a section, hard cuts only. The transition flags the change of part, nothing else.
- **Pattern interrupt** on a line that breaks the story ("90% give up"): face tracked nose-centered, desaturated image, reverb on the voice, in on a one-frame white flash.
- **Continuous camera between animated scenes**: moves of 1.3 to 1.9 s, each move starting before the previous one ends, with speed peaking right at the handoff point. The viewer never sees the image stop.
- Short transitions: 4 to 6 frames (0.13 to 0.2 s at 30 fps).

- **A few frames of waiting break the flow**: once an element has finished coming in, the next one is already moving. Review every handoff and trim the 3 to 6 dead frames.

- **Speed peak locked to the cut**: when a camera move crosses a cut, its fastest point lands exactly on the cut frame. The cut disappears into the motion.

- **Transition born from an element in the scene**: the period becomes the logo, the cursor grows into a disc that covers the screen in 0.3 s (iris).

- **Match on shared motion**: both shots move in the same direction (slide or rotation, 0.3 s, motion blur) and the cut lands in the middle. Opposite directions break the match.
- Lens blur centered on the cut: 0 a few frames before, maximum on the cut frame, 0 after, slow-fast-slow curve.
- Graphic flash of 0.1 to 0.2 s made of 5 or 6 rectangles in Difference blend mode, one to two frames each.

## By genre
| genre | setting |
|---|---|
| reels-talking-head | 14 to 24 transitions/min measured on top of the hard cuts |
| youtube-educational | 1.7 transitions/min, reserved for section changes |

## Common mistakes
- Measurement: analyze.py counts every transition frame as a micro-shot (`T`) and can classify a cut between two title cards with similar backgrounds as a "jump"; check on the contact sheet.
