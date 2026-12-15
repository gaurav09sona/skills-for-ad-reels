# text-story: lessons from real builds

One line per defect an editor (the viral-Short judge) or a machine check found in a film made with this kit, newest last.
A defect that shows up twice becomes an engine/template fix (then it moves to STYLE.md "Vertical pitfalls").
Format: `date slug score: category: what was wrong`

2026-12-03 kit-vertical/r1 stills: size: 3-25 s: the floating column went empty when a photo's top scrolled past the column top (fade by the item top): fixed in engine/chat.js (fade by the lower part, 9:16 photos 52% wide)
2026-12-11 story-pack: buyer feedback (Codex): scenes too simple, little character movement, camera, transitions, storytelling: added the STORY PACK (cast.js 4 acting characters, places.js 7 places, engine/story.js sizes/moves/cuts/subtitles, story-v.js, STORY.md)
2026-12-11 story-pack r2 stills: drawing: avatar people looked see-through (back arm and legs glowed through the torso): the rim light (screen blend) ran after every fill; fixed in characters/cast.js (ink for all parts, then colour + rim per part)
2026-12-11 story-pack art director: look/drawing/pace: (1) chat look missing in the story films: added the frosted glass chat slab (shot field chat), the lit phone on a blurred foreground ledge (fg, default on) and lock-screen time jumps (card time/note) in engine/story.js;
(2) pill bodies, no hands, Ben's hair stain, weak edge: shaped torso + collar + weave, mitten hands, ears, white hair tufts, 14 px ink edge, stronger rim in characters/cast.js;
(3) paired stills, a huge over-shoulder figure cut at the bottom, flat stripe cards, a muddy end: shots 1.3-1.6 s with a new side/size each, ots figure 1.25x whole, lock-screen card default, a bright day shot under the end card
2026-12-11 story-pack art director r2: labels: the chat slab covered heads (teacher + Ben at 0-2 s, the mother at 9-10 s) and the end-card text sat on Ben's face: engine/story.js STORYE.clear zooms the camera out about the feet so every head starts below the slab bottom (only heads under its x range) and below y 1060 under the end card; slab `w`/`dx` slide it off a standing figure
2026-12-13 story-pack r3: labels/framing: engine/safe.js + tools/layout-check.mjs re-copied from _shared (12-11 rule: hero 15-45%, close-ups > 60% at most 20%; the end card finds a clear spot above the heads by itself), so engine/story.js no longer shrinks the cast under the end card; hook teacher moved off Ben's face; demo passes vcheck + layout check
