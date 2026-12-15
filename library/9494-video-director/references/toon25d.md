# Style: toon25d (2.5D cards in a 3D room)

Flat, ink-outlined cartoon characters (canvas-drawn cards that always face the camera) acting inside a lit
three.js room, with world ink lines, thin-lens blur, bloom and a warm night grade. Rendered with Remotion.
Built for the owner's YouTube channel (2026-12-02) and usable for any film in video-director.

- Source of truth: `toon25d` (engine + tools). `install.sh` there copies the kit here as
  `video-director/toon25d/` and this file as `references/toon25d.md`. Edit in the repo, then install.
- Base code: github.com/mromidev/claude-animated-shorts (MIT), restyled: our own cast, night palette, motion.

## When to pick it

| Pick toon25d when | Pick something else when |
|---|---|
| a story with characters who act: two people, a reaction, a choice | the subject is an object or a process (Blender render kit) |
| no voiceover, dialogue in speech bubbles | a voiced explainer with kinetic type (the three.js engine) |
| a recurring cast across a series | paper-collage diagrams and numbers (paper art) |

## Commands

```bash
cd toon25d
bash tools/still.sh <film-id> <frame> out.png [scale]     # one frame (storyboards, checks)
bash tools/stills.sh <film-id> <dir> <scale> <sec...>    # many frames, three at a time -> <dir>/t<sec>.png
python tools/sheet.py <out.png> <img...>                  # contact sheet, 3 across, to review many stills at once
bash tools/render.sh <film-id> out.mp4                    # 60 fps render, frame pairs blended to 30 fps
python tools/check_sheet.py <cast-sheet.png>              # silhouette test after any cast change
cd engine && npx vitest run                               # kit tests
```

Frames are at 60 fps: frame = seconds × 60. A new film is a folder in `engine/src/films/` (see README.md).

## The look (values that were approved)

- Night room: walls `#3d4466` / `#363c5c`, floor `#5a4a5e`, background `#141626`; moonlight `#8fa6ff` from the
  window, warm lamp `#ffb36b`, the laptop screen and phone as cool fills. Accent amber `#ffb020` belongs to the
  inner alarm only; nobody wears it.
- Post: ink 4.2 px near → 2.6 px far; lens blur cInf 9 normal, 15 on close emotional beats, falling to ~4 on the
  final wide; bloom only on lights above 1.0; neutral tone map; GRADE_GOLDEN at 0.55.
- Cast (kit/cast.ts): the Doer (slim, olive tee `#55704a`, rust beanie `#c9772f`) and the Talker (stout, purple
  tracksuit `#6a4bc4`, white stripes, quiff); twins, face seed 4, hair `#1d1712`. Add new characters to cast.ts and
  regenerate the cast sheet; `check_sheet.py` must pass.

## Motion (owner feedback on three test versions)

- One continuous camera inside a world: `kit/camera.ts` moves joined end to end. Ease `glide` (0.5, 0, 0.22, 1) for
  arrivals, `rolling` for the opening (already moving on frame 1), `swing` for the one fast move of a beat. Holds
  are moves with nearly equal keys, so the frame keeps creeping. Never a cut inside a world.
- Motion blur comes from the render: 60 fps blended to 30. Make fast moves fast; do not add blur by hand.
- A still beat (0.3–0.75 s, everything quiet) before the climax; the climax is a force: `kickAt` camera shake +
  lens punch, a flash that arrives hot and cools, a squash on the character (`kit/acting.ts squash`).
- Focus follows the story (who speaks, who reacts, where the result lands).

## Acting (owner: "gestur kaku", "kelihatan ngetik padahal sfx ngetik")

- Characters always act. Arms come from `armPose` every frame: `typingArm` while keys sound (fingers strike in
  turn), keyed gestures (`keyed`) on the words for whoever talks: lean back before a line, into it during, a hop or a
  fist on the punch word, a point at the listener, a shrug and a slump after.
- What the sound says, the picture shows: no typing sound without hands on the keys, no ping without a phone.
- Seated characters sit behind a desk with their hands at keyboard height (`KEYBOARD` pose) beside a laptop whose
  lid is narrow and open toward them, so the camera sees the hands.

## Dialogue (owner: put it by the speaker, never centred at the bottom)

- `kit/bubble.tsx Bubble`: grows out of its tail by the speaker's head, words blur in one by one, follows the head
  through camera moves (`toScreen`). Off-screen or behind-camera speakers pin the bubble to the frame edge on their
  side. Max ~8 words per bubble.
- `Narration` is for a rare story line about a character; it sits above that character.

## Screens (kit/screens.tsx)

Phone and laptop close-ups zoom out of the hand or the screen (the `CloseUp` pattern in films/day-12/Film.tsx) and
show real-looking, animated interfaces: `ChatScreen`, `FeedScreen`, `CheckoutScreen`, `StoryScreen`, `EmailScreen`,
`CodeScreen`, `TerminalScreen`, `DashboardScreen`, inside `PhoneFrame` / `LaptopFrame`. Generic apps only: no real
brand names or logos. Creator stories have `kit/social.tsx`: `InboxScreen` (DMs flooding in), `PostScreen` (snap,
caption, share, likes), `ProfileScreen` (followers climbing), `ShopScreen`, `CameraScreen` and `LiveScreen` (the cast
drawn into a phone camera, REC / LIVE, comments, an End-live sheet), `StaleCodeScreen` (an editor untouched for weeks,
fake typing), `DashboardFallScreen`, `SwipeMailScreen`. Owner: "make the asset more detail", for every asset, not only the example he named.

## Props

`kit/room.ts`: desk, laptop, sticky notes and cards (`card`, `drawSticky`), wall clock, posters, plant, cans,
headphones, controller, pizza box, fireworks in a window, ring light, phone on a tripod (REC/LIVE screen), neon word
sign, follower ticker, build-log wall (a square per day, green when built), parcel, podcast mic, (base, hinge on the far edge, live code screen toward the user, logo on the back),
lamp (returns its light), shelf, window with a night city, block stack, dust in a light. Build new props the same
way: grounded, no floating parts, screens running something.

## What it cannot do

Characters are flat cards: no profile turns, no walking around a table in 3D, no finger-level hand work. Stage
scenes so the camera sees people from the front three-quarter, and let the camera move rather than the people.
