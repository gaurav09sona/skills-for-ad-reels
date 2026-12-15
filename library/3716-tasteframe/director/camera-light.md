# Camera & light

## Camera

1. **One world, one transform.** Lay the scene out once and move one wrapper. Each framing is "world point at screen point at scale". Zoom in log space.
2. **Duration scales with distance.** Use 0.5 s + 1.6 ms/px, clamped to 0.9–3 s. Blur only fast moves (≥ 30 px/frame, 180° shutter). Above about 80 px/frame, use a cut. In a 3D shot the one move spans the whole shot (rule 15); this formula sets only the length of its soft start.
3. **Holds.** By default a hold breathes (about 2.5 % push). A true frozen hold is a deliberate signal for the payoff beat.
4. **Shake follows the mood.** Bright promos get no handheld shake. Documentary or dark moods get operator feel: float on holds, a lagging follow and a small shake on landing.
5. **Vary the move across shots.** Alternate still, travel and whip. Never use the same move on adjacent beats. Inside one 3D shot, keep one move (rule 15).
6. **Readable angles.** Dense text stays frontal. Tilt only narrative shots. At key moments the subject fills ≥ ⅓ of frame height.
7. **Camera carries the promise.** If the film uses depth, the camera travels the whole film, not only the opening. A premium, depth or 3D brief follows the numbers in `director/depth-card.md`; `scripts/check-depth.mjs` fails a flat plan or page. Raise perspective when pulling back.
8. **Element motion is separate from camera motion.** Most energy comes from inside the scene.
9. **Every move has a meaning.**
   - Push-in means "this matters" and ends on a hold.
   - Pull-out reveals context or ends a beat.
   - A slow pan builds anticipation, and a whip means energy or a scene change.
   - Tilt up means power, and tilt down means weakness.
   - Orbit brings a still hero to life.
   - A dolly zoom fits one tense beat only.
   - Movement raises involvement mostly in neutral beats. Mood comes from the content, the cut timing and the sound, not from the move.
10. **The scale ladder.** Open each scene on the widest frame that shows all key elements, and hold it until the layout reads. Then go wide → medium → close. In UI films the ladder is whole app → panel → control. Use wide for scale or isolation, and do not zoom just to fill the frame.
11. **Screen direction.** Set the direction of travel once and keep it across cuts. Crossing the axis needs a deliberate beat.
12. **Drive the camera in screen space.** Interpolate the subject's on-screen size, angle and position, not raw xyz. Check occlusion separately. ✔ agrees with rule 1
13. **Comfort limits.** Cap rotation speed and acceleration, and ease into turns. Slow down when close foreground passes. Fast, high-acceleration moves come only in short, motivated bursts. Camera position is never linear.
14. **Each shot states its viewpoint:** camera height, subject angle, and objective or subjective.
15. **One continuous move per 3D shot.** Soft start, then near-constant speed until the cut: one long ease, never a linear ramp (rule 13). Change shots with hard cuts at story turns. Eased stop-start keys are for UI cards; many eased keys in one 3D shot read as stop-start. Check: count camera keys per shot; more than a start and an end needs a stated reason.
16. **An authored camera never auto-fits.** Meet a fill target with a move planned once. A camera that refits to the subject every frame breathes when a label appears or a subject changes size. Check: camera distance and fov change smoothly through every frame where a label or prop enters; `scripts/check-seek-page.mjs` reports framing pops (Booster Pack).

## Character motion (3D)

1. **One clear act per beat.** A character does one readable act per voice line (sigh, lift, point). Never layer sway, head tilt and arm moves at the same time.
2. **Near-still between acts.** Only a breath: scale or position change under 1.5 %, period 3–4 s. This avoids a dead hold without fidgets. Let the camera carry the motion.
3. **Acts keep their mechanics.** Anticipation before, overshoot and settle after, arcs for hands, pose blends of 4+ frames.
- Check: view a native-fps burst of each act; constant small moves on several body parts read as jitter.

## Light

1. **Light directs attention.** Dim the surroundings, spotlight the subject and keep the speaker lit.
2. **3D hero objects get key, rim and bounce light plus a contact shadow.** Light behaves like the material. Matte or clay finishes are safe. The default glossy-rainbow finish is cheap.
3. **Contrast carries material.** Use dark ground under a lit panel. Allow at most one glint, clipped to the shape.
4. **Motivated light.** Every light has a visible or implied source, such as a UI glow, lamp or window. A light pattern moves with its source. Colour intent lives in the scene lights, and the grade only refines it.
5. **Value first, colour second.** The hero sits about 1 stop away from its background. Run a grayscale test on every key frame. If the hero does not stand out in grayscale, fix the values before the colour.
6. **Contrast ratio = mood, one number per scene.** key:fill 1.5:1 friendly, 2:1 default, 4:1 dramatic, about 8:1 moody. Each stop doubles the light. Key (light or dark ground) and contrast are separate settings.
7. **Build order (3D).** Build and tune the key first: 15–45° off the camera axis and above it. Then add fill (diffuse, tinted to the bounce colour, or a hidden bounce plane). Then add the rim (behind, out of view, thin edge, 0.5–1× key). Use a gradient on large soft panels so glossy products get a falloff reflection.
8. **Temperature.** A warm key with a cool fill or rim gives depth. Warm (2700–3200 K) reads calm, close or pleasant; cool (5000–6500 K) reads alert, tech, calm-clinical or cold. To change the mood, shift the whole key and do not add lights. Change light with the story turn, from a motivated source, never at random. (o)
9. **Light leads attention across cuts.** Put the brightening on the element the next beat depends on, on the same frame as its motion cue. Luminance wins the first glance only, and the layout must do the rest.
10. **2D light.** Every element in a scene shares one shadow direction. A glow is a radial gradient fading to 0 alpha, and each scene gets 1–2 glows at most.
11. **three.js notes (verify):** pointLight.decay = 2 for physical falloff. RectAreaLight casts no shadows, so add a fake shadow plane. Restrict the rim to the subject with layers.
12. Light changes as story beats: no general rule yet. The provisional option is in "Launch-film light" below.
13. **A glow or beam never covers text or the readable face of a card.** Aim the beam at the card edge, or put the glow beside or behind the card. If a lit surface clips while its own light is low, look for a glow or bloom in front of it on screen before tuning lights. Fix exposure with surface albedo or emissive, never by cutting the key. Check: luma p99 ≤ 235 inside every text-bearing card box on each frame it is on screen (`scripts/check-seek-page.mjs`, Booster Pack).

## Launch-film light

- **Base:** high-key studio with soft light and a contact shadow. Use cream/charcoal and one accent as the taste adaptation; the four films do not share one palette.
- **Topic change — provisional repeated move:** reset luminance/colour with a coordinated cream↔charcoal change or a full-frame matte. This supplies a study-based option for the open question in Light rule 12; use it at a story turn.
- **Skip:** shake and sustained alarm colour in this adaptation. Keep the studio calm and the UI readable. A small glitch bar or light flicker is allowed as the idle motion in `director/craft-card.md` §2.


## Craft numbers

- UI moves: 150–375 ms. Enter ≈ 225 ms, exit shorter ≈ 195 ms. Bigger change → longer. Ease out on enter, ease in on exit. (Material, Carbon)
- Keep expressive (slow, showy) motion for 1–2 key moments only. Everything else is productive (fast). ✔ (Carbon + R2 motion budget 1/1/1)
- Film transitions: soft dissolve 6–12 frames, mood dissolve 1–2 s, whip 0.15–0.30 s cut on the blur, match cut = hard cut.
- Motion blur baseline: 180° shutter (half the frame time).
- three.js: fov is vertical. Use setFocalLength: 35 mm ≈ 38° (wide, environment), 50 mm ≈ 27° (natural), 85 mm+ ≈ 16° (product hero). (computed: vfov = 2·atan(12/f))
- Parallax: near moves more than far. Push far layers back in Z instead of animating speed by hand.
- Loop: Reels 3–8 s loops replay best (o). Seam on a matching pose, or use cyclic motion.
- Cover: 1080×1920. Text and face inside the centre 3:4 crop.
Open: camera shake, dolly speed, reveal-light rules — no good source.
