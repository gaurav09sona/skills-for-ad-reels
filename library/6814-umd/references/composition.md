# Composition

Use when: storyboarding shots (step 3) and reviewing contact sheets (step 6). Sources are tutorial-level [B]; thresholds are [I] starting values.

## Allowed
- **One hero per frame.** Two competing focal points mean neither wins. Name the hero of each shot in the storyboard.
- **Hierarchy by weight:** scale, colour, alignment. Make scale differences large; subtle differences read as no difference.
- **Negative space on purpose** ([negative space](negative-space.md)). Empty area pushes the subject forward. A blurred background counts as negative space. A shot that is full everywhere has no focal point.
- **A grid and alignment.** Text and elements sit on a stated grid (columns, baseline, margins). Misalignment must look intended.
- **Depth through overlap, scale, tone and blur.** Plan foreground, midground and background layers and give each a different speed. Parallax needs real separation in Z, and the camera should move through the space, with its origin near the middle of its travel.
- **Safe areas first.** Place text inside the platform's safe area before styling; check with the safe-area overlay in `tools/contact-sheet.mjs --safe`.
- **Scale for the smallest screen.** Judge text on a phone-sized thumbnail, not on the full frame.

## Placing 2D in 3D
- Put type on a plane in the scene with the camera, rather than pasting a flat overlay on top, when depth carries the idea. Keep text planes near-parallel to the frame while they are being read (steep angles hurt legibility [I]); rotate them in and out only during transitions.
- Keep a flat information screen for dense text, data and UI; hand off to it with a camera move that settles square to the frame.
- Keep lighting direction and colour temperature consistent between 2D and 3D layers so they read as one scene.

## Banned (see [bans](bans.md))
- Text clipped, overlapping, or inside the safe margin on any sampled frame (0.5, 0.6).
- Text below the phone legibility floor (1.15).
- Defaults from the genre list: a glowing blob behind a glowing headline, pills and rings (1.7, 1.8).
- A 3D or blend element with no claim in the storyboard.

## Check
1. `tools/contact-sheet.mjs` at cue frames and hold midpoints; open it.
2. **Blur test:** view the sheet small. If the hero of a frame is not obvious in one second, fix the hierarchy.
3. `tools/analyze-boxes.mjs` on sampled frames (needs the route's box collection).
4. Ask of each frame: what is the hero, what is secondary, what could be removed without loss?

Mark unchecked items `unverified`; a script cannot judge hierarchy.
