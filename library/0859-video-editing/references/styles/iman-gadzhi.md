# Iman Gadzhi style (long-form YouTube, business talking head, premium animation)

## Where to put the animation
- **The intro is 2-5x more animated than the body**: 4-10 visuals per minute in the intro, about 2 per minute after that.
- **In the intro**, animate:
  - claims and concepts;
  - numbers;
  - chapter announcements;
  - promises and open loops;
  - autobiographical proof.
- **In the body**, animate:
  - new information;
  - a number;
  - the end of a long, dry explanation, to re-engage;
  - proof.
- **The same chapter element comes back for every chapter**, for example a notebook that opens on the list, then a close-up where the title "decodes".

## Design fundamentals
- **Color pulled from the shoot**: Iman films with a colored light behind him (red, blue); that color becomes the accent for the whole video. Split as 60% dark variant (deep red-gray, for example), 30% light variant (warm white), 10% bright accent.
- **Two fonts**: a sans-serif for almost everything (Creato Display Medium, for example), a special one (serif, script or heavier) for hero words (Apple Garamond, for example), in the accent color with a glow (Deep Glow).
- **Shapes**: squares and rectangles with 30-70 px rounded corners depending on size, sometimes a glowing edge to separate them from the background.

## The four scene types
| type | when | what it looks like |
|---|---|---|
| 3D text written around the subject | intro, strong lines, over A-roll or B-roll | words set in an arc around the cut-out subject, hero word in glowing orange serif, background blurred and darkened into a vignette |
| illustrated scenes (abstract or cartoon) | personal story, emotion | generated images in a consistent style, a character living the scene, text describing it, camera gliding from one image to the next without stopping |
| interface (on screen or full frame) | concept, comparison, list | rounded rectangles with a gray-to-black gradient, glowing edge, icons faded in on the sides, fine grid background |
| 3D | rare, when you need all the attention | three-dimensional elements |

"On screen" variants (between two chapters):
- text and icon at the bottom of the frame;
- objects side by side;
- chart with text at the bottom;
- chart on one half and Iman on the other;
- name lower third.

## Animation
- **Text**: word by word, each word pops in with a fade and blur. After Effects recipe (text animator):
  - position offset downward, blur 10, fill color, opacity 0;
  - range selector: shape "Ramp Up", units "Index", end 0;
  - start animated from 0 to 5 over 1 s.
- **15 fps cadence on the words** (Posterize Time effect) for a cinematic feel.
- **Icons**: pop + fade, fast and smooth.
- **Interfaces**: scale and position pop, fast at the start then slow, over about 2 s; elements come in one after another, always in the same order.
- **Underline**: hand-drawn 3D stroke that draws on (Trim Paths), smoothed.
- **Camera**:
  - always moving slowly (push-in or pan), even on a still illustration;
  - between two scenes, speed peaks right at the transition point;
  - each move starts before the previous one ends: never a stop;
  - two nulls stacked under the camera (null stacking) for smoother moves.
- **Interface background**: solid with a 4-color gradient (gray and two blacks), grid on top (border 1, opacity 25%).
- **Interface rectangle**:
  - 70 px roundness;
  - gray-to-black gradient from one edge to the other;
  - glowing edge (thin Light Sweep + Deep Glow 0.5 in Screen mode);
  - Flaticon icons masked to the rectangle, faded (feathered Linear Wipe) and at low opacity.

## Doable with PremiereCopilot
- The animation plan (where and what): yes, from the transcript.
- Blurred, darkened background behind the subject, slow zoom: partly (timeline_transform, effects).
- 3D text around the subject, Trim Paths, nulls: not in the timeline: write them as an HTML animation (Vibe Motion) or do them in After Effects.
