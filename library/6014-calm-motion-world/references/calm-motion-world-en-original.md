---
name: calm-motion-world
description: A practical guide to calm vertical motion graphics where one small character travels between scenes inside a single continuous world, with no cuts and no wipes. It covers the character's travel, the camera following behind, a path trace that links scenes, cut-out corner elements sliding in from outside the frame, small pops, type reveals, kashida stretching for Arabic words, and a one-sound-per-event sound design that keeps the voice on top. Each technique comes with why it works and starting-point values to tune by eye.
---

# Calm motion in one world: the character walks you between scenes

## The idea in two lines
Instead of changing scenes with a cut or a wipe, let the character itself move, and let the scene change around it as it goes. Every scene is a region of one big world, and the camera follows the character. The eye keeps tracking one thing, so the result feels calm and connected.

All values in this guide are starting points, not rules. Try them, then tune by eye.

## Read this first: every value is editable

**Every number in this guide is a starting point, not a law.** Durations, sizes, offsets and levels are values that happened to work together. What breaks a piece is a mismatch between values (a camera that finishes before the character, a caption louder than the key word, effects that bury the voice), not the values themselves. Change any number, then check that the related ones still agree.

### How to hand this file to an agent
1. Give it this file and a short brief: the idea, the length, the frame shape (vertical, square, wide) and the mood.
2. Say which parts you keep and which you drop (for example: keep the world, the character and the trace, drop the corner elements).
3. Give it what it cannot invent: your colours, your fonts, your copy and your voice recording.
4. Ask for one still frame per beat before the full render, and approve the stills first. A wrong layout is cheap to fix in a still and expensive after a full render.

### You want to change X, touch this
| You want to change | Touch this |
|---|---|
| How long each beat lasts, the total length | The master timeline: beat start = end of the previous phrase + a gap. Change the voice lengths or the gaps, and everything else follows |
| How fast the character travels, how the camera feels | Travel duration (character), camera duration, camera lag, the lead push |
| How light or heavy the line feels | Trace width and head thickness |
| How the corner elements arrive and leave | Corner slide time constant, ease shape, exit duration, size, blur |
| How lively the small pops are | Pop start scale, duration, count, spacing along the path |
| Text weight and rhythm | Caption and key sizes, the gap between them, reveal duration, blur and rise, stagger between lines |
| How far a word stretches | Kashida amount and its duration |
| How loud and how present the sound is | Tick level and count, effect peak level, the dip under speech |
| The voice and effects balance | Voice level, effect dip under speech, background pad level, then measure again per phrase |

### What stays fixed for the same feel
- One continuous world: no cuts and no wipes.
- One idea per scene.
- The character travels between scenes. It replaces any transition effect.
- The path trace links the scenes.
- One signature sound per event, with no pitch-bending sounds.
- The voice always on top.

If you drop one of these, you get a different style. That is fine, but it is no longer this one.

### The rule for the agent
Re-derive the timings for the new piece from its own voice and scenes instead of copying the numbers in this file. Keep every move tied to its sound: if a move gets longer, its ticks spread out with it, and if a move is removed, so is its sound.

## 1. Style rules (what keeps it calm)
1. Every movement eases in and out. No sudden starts, no sudden stops.
2. No cuts, no wipes, no transition effects. The character does the travelling.
3. No rotation on decorative elements. The one allowed tilt is a slight lean on the character while it moves.
4. Decorative elements are transparent cut-outs, with no frame, no plate and no paper edge.
5. Sound: one signature sound per kind of event, soft and consistent. The voice is always on top.
6. A small palette: two or three main colours, one dark, one light cream. Few colours give you an identity.

## 2. The continuous world
**Technique:** Draw each scene as a flat region the size of one frame, and place the regions next to each other in a chain (down, then right, then down...). The camera is a window sliding over this world.

**Why it works:** When a colour change happens because the camera uncovered a new region, and not because an effect was dropped on top, the viewer reads it as a real place. That gives the piece coherence.

**How to do it:**
- Give each scene (or each pair of close scenes) a region with one flat colour.
- Alternate the direction of the chain (down, right, down...) so the movement does not become repetitive.
- Draw every region one pixel bigger on each side so no hairline seams show between regions.
- A very faint grid in the background (thin lines at about 7 percent opacity) that drifts slowly with the camera adds depth without pulling the eye.

**What to change:** the number and order of regions, the colours, the grid opacity and drift. Keep the regions touching and one flat colour per region.

## 3. The travelling character
**Build:** A letter or simple symbol inside a rounded square. The square is the opposite colour of the background and the symbol is the opposite colour of the square. For example, a dark square on a light background.

**Travel between two scenes (the core technique):**
1. The character moves along a gentle curve from its current spot to its spot in the next scene. A starting point is about half a second, with a cosine ease in and out.
2. The camera starts a hair later (about 0.03 s) and finishes its move in about 0.8 s, with a stronger ease in and out (a fifth-power ease) so it arrives and settles softly.
3. Because of the different durations, the character gets ahead of the camera, then the camera catches up and settles. Add a small push in the direction of travel (about 150 to 200 px on a 1080 px wide frame) that rises to its peak at mid-move and returns to zero.
4. At the end, the character sits in its fixed place in the new scene (for example, top centre).

**Why it works:** Speed gives a feeling of real travel. The gap between character and camera keeps the move alive instead of mechanical.

**A test you must run:** Compute the character's position on every frame. It must never leave the frame, and it should never come closer than about 30 px to an edge.

**Lean:** Tilt the character a little in its direction of travel, in proportion to its horizontal speed (a maximum of about 9 degrees). It adds a feeling of speed and returns to zero when the character stops.

**Optional ball form:** In a timeline-style scene, morph the square into a circle over about 0.4 s, and morph it back at the end of the move.

**What to change:** travel duration, camera lag and duration, the size of the lead push, the lean angle. Keep the camera finishing after the character, and keep the character inside the frame.

## 4. The path trace
**Technique:** Record the character's position in the world 60 times a second, and draw one continuous thin line through the positions it has already visited.

**Details:**
- Keep the width constant and light (about 6 px). You can make the head of the line (the newest part) a bit thicker, relaxing to normal in about half a second.
- The line takes the opposite colour of the background it is on, so it changes colour as it crosses from region to region.
- The line is fixed in the world, not on the screen. That is why, when the camera moves, you see it stretching behind the character and you see where the character came from. It is what ties the scenes together.
- No physics, no wobble, no lag. It is only a trail of the path.
- Hide it behind the character's square (cut a mask in the shape of the square out of the line layer) so it looks as if it comes out of the character.
- Never let it cross text. Before drawing the line, compute the rectangles of the text on screen and erase an area about 25 to 30 px around each from the line layer.

**What to change:** line width, head thickness and its relaxing time, the text-clearance margin. Keep it world-fixed and hidden behind the character.

## 5. Cut-out elements in the corners
**Idea:** Simple symbols (tools, icons) as transparent cut-outs that slide in from outside the frame toward the corners and settle with about half of each one visible and the other half cropped by the frame edge.

**Drawing:** Draw each symbol with an outline and a calm gradient, then convert it to a dot-screen print pattern (dots at 45 degrees, a cell of about 11 px on a 640 px canvas). The result is alpha only, and you tint it with a palette colour when you draw it. This gives a warm, paper-print feel with no background.

**Entry:** The distance from its final spot shrinks exponentially along the corner diagonal: distance = size x e^(-time / 0.2). It arrives fast and brakes hard before it stops (a heavy ease-out). Leave about 100 ms between one element and the next.

**Exit:** Reverse the move: it accelerates along the same diagonal until it is out of the frame, over about 1.5 to 2 s. Start the exit a little before the character starts its next move so the frame is not crowded.

**Details that make the difference:**
- Motion blur: when speed passes a threshold (about 250 px per second), average about nine small time samples of the motion.
- A soft shadow under the element: copy the alpha, push it down about 14 px, blur it about 6 px, and place it under the element at about one third opacity in a warm dark tint. Use a lighter shadow on dark backgrounds.
- Blur the large elements very lightly (about 2.5 px) so they feel closer to the camera.
- No rotation at all.
- Put two or three elements in each scene in opposite corners, at different sizes (roughly 300 to 500 px).

**What to change:** which symbols, how many per scene, sizes, the slide time constant (smaller is snappier), exit duration, blur and shadow strength. Keep the heavy ease-out and no rotation.

## 6. Small pops
Small elements that appear on the trace or next to the character, as if they sprout from the path.
- Scale from about 27 percent to 100 percent: scale = 0.27 + 0.73 x easeOut(time / 0.6 s), where easeOut(x) = 1 - (1 - x)^3.
- No overshoot (it does not grow past full size and come back). No rotation.
- Exit: shrink to zero in about a third of a second.
- Use only a few (three or four) spread along the path at different distances, with timing tied to words in the voice.

**What to change:** start scale, duration, how many, and where along the path. Keep no overshoot.

## 7. Type
**Structure:** A small line of text (the caption) over a big key word. Measure the gap between the ink of the two lines and fix it (about 70 to 90 px). Centre the block vertically and horizontally. Make the key word huge, so it fills most of the frame width.

**Reveal:**
- Opacity from 0 to 1 with an ease-out, a blur that falls from about 14 px to zero, and a small rise from below (about 30 px), all in roughly half a second.
- The key word starts a tenth of a second after the caption.
- Exit: the reverse, but faster (a third of a second), drifting up slightly.
- Keep the caption a bit less opaque (about 85 percent) so the key word is the most important thing on screen.
- Give only the key word a simple offset shadow, a few pixels, in a palette colour.

**Timing:** The text appears just before the phrase is spoken (about 50 ms) and leaves before the next phrase starts. If the character is about to move, the text leaves a little before the move so it does not get dragged along with the camera.

**Use two typefaces:** a bold, elegant one for the big words and a plain, clear one for the small lines. Check that your drawing tool joins Arabic letters correctly.

**What to change:** caption and key sizes, the ink gap, reveal duration, blur and rise, the stagger, the shadow offset. Keep the key word the most important thing on screen.

## 8. Kashida stretch instead of scaling letters
This technique is for Arabic and other connected scripts. If you want a word to stretch on screen, do not scale or pull the letters. Use the kashida, the horizontal stroke that joins connected letters.
- Mark the places in the word where a kashida is allowed (between letters that connect).
- Redraw the word on every frame with a kashida amount that grows gradually (for example from 0 to about 200 px of extra width), with an ease in and out, over most of the time the word is being spoken.
- Why: the letters keep their shape and stroke weight, so the word looks elegant and not distorted. Scaling and pulling ruin the design of Arabic letters.
- For Latin scripts the equivalent is tracking (letter spacing) animated smoothly. Do not stretch the glyphs.

**What to change:** the maximum kashida amount, its duration and ease, and where kashida is allowed. Keep the glyphs unscaled.

## 9. Sound: one signature sound per event
**Principle:** Each kind of event has its own sound, and it stays the same every time. This trains the ear to the rhythm.

**The character's movement sound (a sound that works):** A very short digital tick. A burst of high-frequency noise (about 3.5 to 10 kHz) that starts in under a millisecond and dies quickly, plus a faint ping at about 2.2 kHz and a touch of room. Length: about 120 ms.
- One tick at the start of the move, four softer ticks along the move (each about 18 percent quieter than the one before), and one tick at arrival.
- On longer moves, add more ticks, but keep them quieter.

**Other sounds:**
- A soft wooden tap when a word lands on screen (a low steady pitch with a tiny click).
- A short puff of air when a corner element enters.
- A small pop at a steady pitch for the small pops.
- A calm noise-only sound for the kashida stretch.

**Rules that saved a lot of trouble:**
- No sound whose pitch rises or falls, and nothing with vibrato. It can sound like an animal or a voice and it ruins the mood.
- No stock-pack sounds (the classic whoosh and riser). They make the piece feel like it has a ready-made effect dropped on it.
- No cloth or paper sounds if you want a clean digital feel.
- No separate sound for the scene change. The character's movement sound is the transition sound.

**Mix:**
- The voice is the anchor. Set its average level to about 16 dB below full scale on every phrase.
- The sound effects stay clear and forward in the gaps and on the beats, not hidden. Do not solve a balance problem by turning the effects way down.
- Lower the effects by only about 3.5 dB while someone is speaking, with a smooth fade (about 80 ms in and out).
- If you add a very quiet background pad, lower it another 6 dB or so under speech.
- Measure it with numbers: the voice's average level against the effects' highest peak in the same phrase. Do not rely on your ears alone.

**What to change:** tick count and spacing, tick level, the dip under speech, the pad level, the tone of the click. Keep one sound per kind of event and no pitch movement.

## 10. The voice-over
- Calm, clear, warm. No extra hype and no newsreader tone.
- Record or generate each phrase as its own file, and check the spoken text of each one. If a phrase is wrong, redo it.
- Never speed the voice up to reach a target length. The final length comes from the real speech. Tell the client or your audience the real length.
- Trim the silence at the start and end of each file (about 50 ms before the speech and 80 ms after), and level every phrase to the same loudness.

**What to change:** the voice, the pace of the read, the gaps. Keep the real length driving the timeline.

## 11. The procedure, start to finish
1. Write the script in short phrases. Each phrase is one idea.
2. Record the voice, one phrase per file. Check the text, trim the silence, and measure each phrase's length.
3. Spread the phrases over scenes. Each scene, or pair of close scenes, is one coloured region of the world.
4. Compute the timeline from the real voice lengths: the start of each phrase = the end of the previous one + a small gap (0.2 to 0.4 s). Put the character's travel between phrases, so that the next phrase starts when the character is about to arrive.
5. Draw the world: the regions, the colours, the faint grid.
6. Build the character and its path: its fixed spots in each region, the moves between regions, and the delayed camera.
7. Add the path trace and the erasing of text rectangles around it.
8. Add the text on the computed timings, plus any block specific to a scene (cards, a typing box, a table, a timeline).
9. Add the corner elements, then the small pops.
10. Do a still-frame test: one frame per second, and four frames on every move between scenes. Look for: a line crossing text, an element covering a word, a character near an edge, a crowded frame.
11. Render all the frames as images. Render in resumable batches, and before assembling, open every image and check it is intact.
12. Build the sound: the voice first, then the effects, then measure the balance per phrase.
13. Export at a fixed frame rate (30 frames per second) and merge the sound. Check the final length and frame count.

## 12. Common mistakes and how to avoid them
- **The camera is glued to the character exactly:** It will look as if nothing moves. You need a small timing difference.
- **Constant-speed motion:** It feels mechanical. Always ease.
- **Small text:** Vertical video is watched on phones, so the key word must be huge.
- **Too many elements in a corner:** Two or three is enough. Vary their sizes.
- **A different sound effect for every move:** Keep one steady sound and change only the number of ticks and their strength.
- **An effect that sits above the voice:** Go back to measuring the balance with numbers.
- **The trace crossing the text:** Erase the text rectangles from the trace layer.

## 13. Final checklist
- No cut and no wipe anywhere.
- The character stays inside the frame the whole time.
- Every text is visible before its phrase and gone before the move.
- Nothing rotates.
- No sound with a changing pitch.
- The effects are clear next to the voice, and the measurements are saved.
- The real length is known and communicated.
