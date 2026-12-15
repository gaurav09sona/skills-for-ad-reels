# Cinema-grade techniques carried over to HyperFrames

Source: `skill/motion-design/SKILL.md` from the "claude-motion-design" repository (Raphaël Aubry, Howseen AI, MIT license, text in `LICENSES/claude-motion-design-MIT.txt`), read in full on October 10, 2026. The author renders his films with his own engine (HTML + `seek(t)` + Playwright). This file keeps what improves quality and translates it into HyperFrames (HTML + GSAP, one paused timeline per composition, frame-by-frame render with `npx hyperframes render`, on Windows).

How to read each entry:
- **What**: the technique.
- **Why**: what it brings to the picture or the sound.
- **In HyperFrames**: how to write it.
- **Author's values**: his numbers, as is. Anything that is not his is marked "(motion-barel addition)": a starting point to validate by eye, not a proven value.
- **Projects**: ad, music video, jingle, TV opener.

HyperFrames reminder: the engine seeks every frame in the timeline itself, so the author's determinism rules (no clock, no CSS transitions, no `Math.random`) apply as is. Before any camera or keyframe move, read `/hyperframes-keyframes`; before hand-writing a move, search the catalog first (`npx hyperframes catalog --query "<the effect, in English>"`).

## Quick guide by project type

| Type | Priority techniques |
|---|---|
| Ad (15 to 60 s) | narrative chain, sound-off version, "Example data" rule, springs, floods, revealed text, cursor if it's a digital product, critique grid |
| Music video | beat map, drop on the action, camera punches on the beat, targeted motion blur, jump detection |
| Jingle (3 to 10 s) | logo reveal, sheen sweep, circular flood, SFX timed to their peak, clean loop |
| TV opener | safe margins, legibility, broadcast loudness (not −14 LUFS, see § 9), jump-free edits, determinism |

---

## 1. Springs and curves

**What.** Every arriving move follows the exact response of a damped spring (closed-form formula, not a step-by-step simulation). A value that receives several successive targets is the sum of one spring per change. Linear motion is banned, except for continuous rotation.

**Why.** A spring starts fast and settles gently, with at most a slight overshoot: that is what separates "expensive" motion from "cheap" motion. The author finds that a cartoon bounce is the first giveaway of a low-budget animation.

**In HyperFrames.** GSAP has no native spring, but it accepts a function as `ease`. The function below reproduces the exact response; the tween duration must cover the settle time (table below), otherwise the forced return to 1 at the end of the tween creates a jump.

```js
// Damped spring, exact response (mass 1). k = stiffness, d = damping, dur = tween duration in s.
function springEase(k, d, dur) {
  const w = Math.sqrt(k), z = d / (2 * Math.sqrt(k));
  const x = (t) => {
    if (z < 1) { const wd = w * Math.sqrt(1 - z * z);
      return 1 - Math.exp(-z * w * t) * (Math.cos(wd * t) + (z * w / wd) * Math.sin(wd * t)); }
    if (z === 1) return 1 - (1 + w * t) * Math.exp(-w * t);
    const r = w * Math.sqrt(z * z - 1);
    return 1 - Math.exp(-z * w * t) * (Math.cosh(r * t) + (z * w / r) * Math.sinh(r * t));
  };
  return (p) => (p <= 0 ? 0 : p >= 1 ? 1 : x(p * dur)); // exact 0 and 1 at the endpoints
}
tl.to("#carte", { y: 0, duration: 0.5, ease: springEase(320, 30, 0.5) }, 1.2);
```

For a sum of springs (a value that changes target three times), two GSAP tweens on the same property do not add up: the last one to write wins. Animate intermediate objects (one per change) and compose the final value in a single function of time; then validate with `npx hyperframes check` (motion-barel addition).

**Author's values.**
- Stiffness/damping presets: snappy UI 320/30, containers and camera 170/26, heavy type and logos 120/24, playful mascots 180/12.
- Anti "AI look" rule: damping ratio ≥ 0.72, small overshoot, never a cartoon bounce.
- Named curves: `io` (cubic in-out), `out`, `in`, `o5`, `expo`. For LinkedIn loops: `cubic-bezier(.6,0,.2,1)` and `cubic-bezier(.2,.8,.2,1)`.
- A settle is never stepped in 3-frame increments: a frame-by-frame law, biggest step first.
- Geometric exits ×1.5 (each frame moves 1.5 times faster than the one before).
- No frozen frame except the final hold: keep a living micro-drift, end cards included.
- The next shot is already moving as it comes in, in the direction of the previous exit.
- The leading and trailing edges of a stretching indicator follow two different springs.
- Real-world trap: a curve solved by bisection returns about 1e-9 at 0, and an `if (e > 0)` test fires too early (a whole disc showed up 2 s ahead of time). Return exact 0 and 1 at the endpoints.

What these presets give (motion-barel calculation, mass 1, settled to within 0.1%):

| Preset | Damping ratio | Overshoot | Recommended tween duration |
|---|---|---|---|
| 320/30 | 0.84 | 0.8% | 0.5 s |
| 170/26 | 1.00 (critical) | 0 | 0.75 s |
| 120/24 | 1.10 (overdamped) | 0 | 1.1 s |
| 180/12 | 0.45 | 21% | 1.2 s |

The 180/12 "mascot" preset breaks the 0.72 rule: keep it for characters. For GSAP without a custom function, `power4.out` comes close to 170/26 over 0.75 s (maximum deviation about 10% of the travel); `expo.out` is more abrupt at the start (maximum deviation about 24%).

**Projects.** All. Ad and opener: 170/26 and 120/24. Jingle: 120/24 on the logo.

## 2. Camera: zooming in log space

**What.** A single transform on a "camera" container, driven by `[t, zoom, x, y]` keys, eased segments, zoom interpolated in log space. Never a zoom in immediately followed by a zoom out.

**Why.** The perceived speed of a zoom depends on the scale ratio, not the difference: going from ×1 to ×4 linearly feels fast at first and sluggish at the end. In log space, every doubling takes the same time and the move feels even.

**In HyperFrames.** A `div#camera` that wraps the scene. An easing curve that turns progress into a logarithmic zoom, with no `onUpdate`:

```js
// Zoom from z0 to z1, even on a log scale, smoothed by the "base" ease.
function logZoomEase(z0, z1, base = "power2.inOut") {
  const e = gsap.parseEase(base);
  return (p) => (z0 * Math.pow(z1 / z0, e(p)) - z0) / (z1 - z0); // z0 ≠ z1
}
tl.to("#camera", { scale: 3, duration: 1.4, ease: logZoomEase(1, 3) }, 4.0);
```

To zoom toward a point, set `transform-origin` on that point before the move (changing it during the move causes a jump). Camera punches on the beat: a second `#punch` container inside `#camera`, so it doesn't conflict with the main zoom:

```js
beats.forEach((tb) => tl.fromTo("#punch", { scale: 1.012 }, { scale: 1, duration: 0.35, ease: "expo.out" }, tb));
```

**Author's values.**
- Beat punch: +0.012 per beat; +0.03 per bar after the drop; exponential decay (constant not given; 0.3 to 0.4 s with `expo.out`, motion-barel addition).
- Cut on motion: cut at peak velocity; same direction AND same speed on both sides; the zoom keeps the sign of its change across the cut; transition blur proportional to size (about 10 px for text, 18 to 20 px for the full frame).
- Explicit `z-index` on every layer; `visibility: inherit` (not `visible`) for children of a hidden parent.
- With a scaled camera, measure text with `canvas.measureText`, not with DOM rectangles.

**Projects.** Music video (beat punches), ad, opener (slow, no punches).

## 3. Word-by-word text reveal

**What.** Each word rises out of a mask (`translateY` of 105% inside an `overflow: hidden` parent), offset by 55 ms from the previous one, with a slight rotation. Accent words get a sliding gradient (`background-clip: text`).

**Why.** The mask gives a crisp entrance, with no blurry fade; the offset creates a reading rhythm; the rotation adds life without clutter.

**In HyperFrames.**

```html
<h1 class="titre"><span class="m"><span class="w">Le</span></span> <span class="m"><span class="w">direct</span></span></h1>
<style>
  .m { display: inline-block; overflow: hidden; vertical-align: top; padding: 0.12em 0; margin: -0.12em 0; }
  .w { display: inline-block; }
</style>
```
```js
tl.from(".titre .w", { yPercent: 105, rotation: 3, transformOrigin: "0% 100%",
  duration: 0.7, ease: "expo.out", stagger: 0.055 }, 2.0);
```

The 0.12 em padding (motion-barel addition) keeps the mask from clipping accented capitals (É, À) and descenders (g, ç), which are common in French. For French copy: keep the apostrophe attached to its word ("l'image" = a single block) and keep the non-breaking space before ": ; ? !" inside the same block. Accent gradient: `background: linear-gradient(90deg, A, B, A); background-size: 200% 100%;` then tween `backgroundPosition` from `"0% 50%"` to `"100% 50%"`, in shades of the single accent color.

**Author's values.**
- 55 ms offset; 105% rise; "small" rotation (no number given, 2 to 4° suggested).
- Text that changes inside a shape that is transforming gets its own mask.
- Text that must stay sharp during a transition: never scale up a blurry copy, only fade the fill color.
- Captions: 1 to 3 words as "pop" or karaoke of 3 to 7, at least 0.7 s on screen, at most 17 characters/s, no 1-to-3-frame gaps, a word lights up on its start frame, never before; word-level timing from Whisper, deleting words hallucinated over a trailing silence.
- Product film: every title on ONE line.

**Projects.** Ad, opener (names, titles), music video (lyrics), jingle (tagline).

## 4. Circular floods

**What.** A disc of color grows from the source object, covers the whole screen, then shrinks into the next object. Shared objects carry the continuity: the bubble takes its words into the flood, the button takes its label into the page.

**Why.** A transformation replaces a cut: the eye follows a single object from start to finish, which gives the feel of a oner.

**In HyperFrames.**

```js
// Radius that overshoots the farthest corner by 5%.
function floodRadius(cx, cy, W = 1920, H = 1080) {
  return 1.05 * Math.max(Math.hypot(cx, cy), Math.hypot(W - cx, cy), Math.hypot(cx, H - cy), Math.hypot(W - cx, H - cy));
}
const R = floodRadius(640, 720);
tl.fromTo("#aplat", { clipPath: "circle(0px at 640px 720px)" },
  { clipPath: `circle(${R}px at 640px 720px)`, duration: 0.32, ease: "power3.in" }, 8.0);
```

The catalog also offers ready-made circular irises (`npx hyperframes catalog --query "circle iris reveal"`).

**Author's values.** Cover the farthest corner (`hypot` to all 4 corners × 1.05) in 0.3 to 0.35 s, then contract into the next object. Curve not specified (`power3.in` suggested).

**Projects.** Ad, jingle, opener (segment change).

## 5. Animated beams and glowing borders

**What.** A streak of light that runs along a curve between two elements ("Animated Beam") or travels around a card ("Border Beam"). The author ported them from React components in the 21st.dev registry ("Animated Beam" and "Border Beam" are components of Dillion Verma's Magic UI library, MIT license) to his time-controlled engine, without ever running the original component.

**Why.** Shows a flow (data, signal, connection) without text. Useful for a control-room diagram or a signal path.

**In HyperFrames.**
- Beam: an SVG `path` with `stroke-dasharray: 120 L` (L = `path.getTotalLength()`), then tween `strokeDashoffset` from 120 to −L, curve `power1.inOut`.
- Border: a pseudo-element in `conic-gradient(from var(--a), transparent 0 80%, ACCENT 90%, transparent 100%)` masked to the outline only, and tween the variable: `tl.to(".carte", { "--a": "360deg", duration: 3, ease: "none", repeat: 2 })`. Continuous rotation: the only case where a constant speed is allowed. A finite number of repeats, never `repeat: -1`.

**Author's values.** None in the SKILL.md (reference implementations live in folders that are not provided). The author's guardrails: no particles, no glowing chrome, a single accent color. One beam at a time.

**Projects.** Technical product ad, tech show opener, jingle (rarely).

## 6. Sheen sweep

**What.** A slanted band of light crosses a logo or a card once.

**Why.** Signals "it's done, it's polished" on the final shot, without moving the object.

**In HyperFrames.** A `linear-gradient(105deg, transparent 40%, rgba(255,255,255,.55) 50%, transparent 60%)` layer above the logo, masked by the logo's shape (`mask-image: url(logo.svg)`), tween `xPercent` from −100 to 100 over 0.8 s, `power2.inOut` (values are a motion-barel addition).

**Author's values.** Listed among his reference effects, with no numbers. Logo reveal from a line: squash the real logo vertically (`scaleY` from 0.014 to 1, an "eye opening") with the solid line overlaid during the first 12%, never a crossfade between a drawing and the logo image (gray ghost).

**Projects.** Jingle, end of an ad, end credits.

## 7. Cursor

**What.** A drawn cursor that moves, clicks, and triggers the screen change on the exact frame of the click.

**Why.** In a product film, the click is visible causality: "I press, it transforms."

**In HyperFrames.** A custom-drawn SVG arrow (not an operating system icon). Curved path by giving different curves to `x` (`power2.inOut`) and `y` (`power1.inOut`). Click: `scale` 0.85 over 0.06 s then a spring return at 320/30, the button's pressed state on the same frame, the click sound timed to that frame by its peak (§ 10). Values are a motion-barel addition; the catalog has a "cursor UI demo" template.

**Author's values.** The typical brief: "screen 1 transforms into screen 2 on a cursor click." Keystrokes follow the same character-by-character rhythm as the typing animation.

**Projects.** Software ad, tutorial, product demo.

## 8. Sub-frame motion blur

**What.** Each final frame is the average of several instants taken across a fraction of the interval between two frames (the shutter). Fast motion then leaves a trail, as in live-action footage.

**Why.** Without blur, fast motion stutters (strobing). With too much blur or too few samples, you get "ghosting" (distinct copies) or mush.

**Author's values.**
- 6 to 8 sub-frames per frame for fast moves; 4 gives ghosts.
- Shutter 0.5 (180°, the cinema look); 1.0 (360°) smears.
- Adaptive sampling: still frame 1 sample, motion ≤ 20 px per frame 4, beyond that `ceil(px/5)` up to 64.
- Never blur across a hard cut: every sub-frame stays on the same side of the cut as the frame center.
- Targeted blur rather than full-frame blur: only the 1 to 3 "snapped" moves; never on text meant to be read, nor on a move of less than one element width per frame.
- ×2 supersampling (render at double resolution, Lanczos downscale) for sharp text: cheaper than blur on still type.

**In HyperFrames, in order of preference.**
1. **The registry's `motion-blur` component** (targeted blur, the route that matches the author's rule): `data-hf-motion-blur` attribute on the moving element. HyperFrames defaults: 720° shutter, 16 samples. For the author's 180° look: `data-hf-motion-blur='{"shutterAngle": 180, "shutterPhase": -90, "samplesPerFrame": 8}'` (the phase is minus half the angle, to center the window). Only works on transform properties (`x`, `y`, `scale`, `rotation`, skew, 3D), not on `left`/`top`. Do not use it together with the engine's `motionBlur` option on the same move: it would be blurred twice. See `/hyperframes-animation`, file `references/motion-blur.md`.
2. **The engine's `motionBlur` option**: full-frame blur at render time (video and canvas included), invisible in preview. Check the exact name of the setting in the documentation for the installed version.
3. **Render at a multiple frame rate, then blend with ffmpeg `tmix`** (the author's method). Local rendering accepts 1 to 240 fps (`--fps 25`, `50`, `120`, `240`, or a fraction such as `30000/1001`) in version 0.8.143: for a 30 fps film, rendering at 120 fps gives 4 sub-frames per frame (8 at 240 fps), at the cost of a render time multiplied accordingly (to be re-validated on the installed version). Basic command, here at 60 fps (2 sub-frames, which the author already classes as "ghosting"): adapt `--fps` and `tmix=frames` to the number of sub-frames you want:
   ```
   npx hyperframes render --fps 60 --quality delivery --output rendu60.mp4
   ffmpeg -i rendu60.mp4 -vf "tmix=frames=2,select='eq(mod(n\,2)\,1)',setpts=N/30/TB" -r 30 -an flou30.mp4
   ```
   Then remux the audio (`-i flou30.mp4 -i mix.wav -c:v copy -c:a aac -b:a 256k`). The cloud render accepts 1 to 240 fps, but it sends the project to HeyGen: rule it out for a client project unless the client agrees.
4. **Sharp text**: `--resolution 4k` (supersampling through `deviceScaleFactor`), then `ffmpeg -i rendu4k.mp4 -vf scale=1920:1080:flags=lanczos ...`.

**Projects.** Music video (punches, whip pans), ad (product entrance), sports opener. Avoid on slow text openers.

## 9. Music: beat map and a drop timed to the action

**What.** Before any animation, a beat map (`BEATMAP.md`): tempo, length of one beat, every scene placed on a beat, and the **drop** (the moment the music "lands") timed to the strong visual moment (flood, logo, big reveal). Nothing stays still for more than a second.

**Why.** A picture that hits together with the music reads as intentional; a few frames off, it looks like a mistake.

**The author's method.**
- Find the drop by energy, never with a program's automatic grid: energy per bar in the low band and the full band, then 20 to 50 ms windows around the jump. Real-world example: an automatic grid off by 2 beats.
- Start the track at `drop_in_track − drop_in_film`.
- Remake mode: stretch the track by 8% at most and cut on bar lines so the drops land at the right moments.
- Timing an element's entrance to a musical cue: allowed offset ≤ 0.15 s (≤ 0.10 s for a small entrance). Cue strength = 0.45 × attack + 0.25 × contrast + 0.20 × RMS + 0.10 × bass.
- Tempo and character: 60-80 BPM solemn, 90-110 flowing, 115-123 elegant, above 125 energetic.
- Loudness (recipe from the original repository, not adopted by the skill for delivery): two-pass `loudnorm` at −14 LUFS, true peak −1.3 dBTP; music ducked about 9 dB under a voice. The skill delivers at -16 LUFS / -1.5 dBTP (web) and -23 LUFS / -1 dBTP (TV), with fixed gain: see `delivery-and-standards.md`.

**In HyperFrames.**
1. `python -I scripts/analyse_musique.py morceau.mp3`: estimated tempo and second-by-second energy (full band / low band) over 48 s. The drop is the second where the low band jumps; then refine by ear or in an audio editor, to within 20-50 ms. This script is indicative only: it can be off by a factor of 2 or 3/2 (on the shipped track it gives 62 instead of 93) and, on a file shorter than 70 s, it gave a wrong tempo or an error before the fix on line 16. For the tempo, the reference is `calage_musique.py` (preferred range 80 to 160 BPM, confidence and neighboring octaves reported), to be confirmed by ear; for a track from the skill, use the cue sheet.
2. `npx hyperframes beats` shows the beat grid in the Studio (see `/hyperframes-cli`, `references/beats.md`).
3. Trim the track upstream rather than looking for an offset attribute: `ffmpeg -ss <track_drop − film_drop> -i morceau.mp3 -t <duration> musique.wav`, then place it in the composition (see `/hyperframes-audio`).
4. Two-pass `loudnorm` loudness (recipe from the original repository, not used by the skill for delivery: see `delivery-and-standards.md`):
   ```
   ffmpeg -i mix.wav -af loudnorm=I=-14:TP=-1.3:LRA=11:print_format=json -f null -
   ffmpeg -i mix.wav -af loudnorm=I=-14:TP=-1.3:LRA=11:measured_I=..:measured_TP=..:measured_LRA=..:measured_thresh=..:linear=true mix_norm.wav
   ```

**motion-barel correction.** Do not deliver at −14 LUFS: it is Spotify's normalization level (and, according to third-party measurements, YouTube's), not a delivery target. The skill delivers at -16 LUFS / -1.5 dBTP for the web and at -23 LUFS / -1 dBTP for TV (EBU R 128); for a **TV opener or a spot aired on broadcast**, check the channel's delivery spec.

**Projects.** Music video (essential), ad, jingle, opener.

## 10. SFX timed to their peak

**What.** Each sound effect is placed so that its measured peak (the maximum of |amplitude|), not the start of the file, lands on the action frame.

**Why.** An SFX file often starts with a few dozen milliseconds of air or attack: placed by its start, the impact arrives one or two frames late.

**In HyperFrames.** Measure the peak: `t_pic = np.argmax(np.abs(x)) / sr` (numpy, on the decoded file). Start the audio clip at `t_action − t_pic`. Gain between 0.04 and 0.3. Fade out the tail.

**Author's values.**
- Gain 0.04 to 0.3; tail fade; delivery level: see `delivery-and-standards.md`.
- Keystrokes at the same rhythm as the animated typing.
- "Premium" films: a few soft impacts, cut anything loud or out of place.
- Synthesis option when no sound is supplied: click = short decaying sine, pop = rising sine, dull thud = falling sine, whoosh = windowed noise, all on the same timeline.

**Projects.** Ad, jingle (central), opener, music video (with restraint).

## 11. "Product film mode": the product film

**What.** A 45 to 75 s film that shows the product in action, built as a chain.

**The narrative chain.** The problem in the customer's own words (3 to 5 s) → each step PRODUCES what the next one uses (the object that comes out of a step becomes the next scene, one continuous camera, no hard cut) → a measurable result on screen → a twist on the price → final call to action. Each step lasts 2 to 7 s; every element finishes its animation and stays readable for at least 1.5 s.

**A version that works with the sound off.** The version on a website's home page autoplays muted: the animated type carries the message on its own. The author's test: show the loop with the sound off to someone; if they can sum it up in one sentence ("the button turned into a player"), it works; if they hesitate, too many things are moving.

**Safe margins.** 110 px in 16:9, 80 px in 9:16; in 9:16, text fits inside the central 1080×1080 square, decided at the storyboard stage. motion-barel addition for TV: also respect the safe areas from the EBU R 95 recommendation (titles within 90% of the frame, action within 93%), to be checked against the text of the recommendation.

**Screens rebuilt, never pasted.** Scan each screenshot in enlarged tiles, extract ONE UI token file (exact colors by pixel sampling, fonts, radii, shadows, borders, spacing), rebuild components that animate element by element (cascading rows, counters, gauges, typing, cursor, toggles). Compare side by side until it is recognizable at first glance.

**FR/EN dictionary from the start.** No hard-coded text; a single FR/EN dictionary; English written like US software UI copy, French reusing the exact labels from the screenshots. In HyperFrames: text lives in composition variables, and one render per language with `npx hyperframes render --batch languages.json --output "renders/{name}.mp4"` (see `/hyperframes-core`, `references/variables-and-media.md`). Keep the same timeline for both languages; check that the French, about 20% longer, still fits on one line (motion-barel addition).

**Anonymize.** One single fictional company everywhere (same domain, same products, same competitors in both languages); no real clients, competitors or people; a neutral avatar. Images that contain text are redone.

**Full treatment (on request).** A "motion bible" of 30 to 40 checkable rules; 5 competing concepts (oner, cut on the beat, metaphor, glass world, director's cut) decided by a jury; after v1, 7 critiques (motion, image, sound, story, muted legibility, UI fidelity and translations, brand rules) over at least 3 rounds, each defect with frame numbers, severity and a measurable fix; a version only replaces the previous one if it wins a side-by-side comparison (version log). Deliverables: 16:9 and a recomposed (not cropped) 9:16, without voice and with FR/EN voice, separate WAV stems.

**Formats.** Write the scenes against a layout function, then render 9:16, 1:1, 16:9 and 4:5 from the same timeline by recomposing text and UI per format, never by cropping.

**Projects.** Ad (product, service, app), corporate film, offer presentation.

## 12. Critique grid scored out of 10

**What.** Before and after the full render, look at your own frames and score yourself harshly.

**Why.** The author finds that the "AI look" goes away over 2 to 4 rounds of critique. The judge must not be the builder.

**Contact sheets (ffmpeg, they work on Windows).**
```
ffmpeg -i final.mp4 -vf "fps=2,scale=270:-1,tile=6x5" -frames:v 1 planche.png
ffmpeg -ss <t-0.1> -i final.mp4 -vf "scale=320:-1,tile=12x1" -frames:v 1 bande.png
ffmpeg -i final.mp4 -vf "fps=1,scale=360:-1,tile=5x3" -frames:v 1 telephone.png
ffmpeg -stream_loop 1 -i final.mp4 -c copy boucle.mp4
```
(overview; 12 frames around a fast move; legibility at 360 px; loop seam). On the HyperFrames side, before the render: `npx hyperframes snapshot --at t1,t2,t3` and `npx hyperframes check --snapshots`.

**The 7 criteria, scored from 1 to 10.** Hook in the first 2 seconds · legibility at 360 px · motion quality (springs, no dead frame) · variety (something new every 2 to 4 s) · composition · accuracy of brand and data · sound sync.

**Rules.** Write down the 3 worst problems with their timecodes. Fix them, redo only the affected seconds, score again. **Repeat until every score reaches 8.** Per-shot variant: capture a frame on each beat and 0.3 s after, score each shot (legibility, rhythm, shape continuity, brand, loop), fix only the shots at 7 or below, don't touch those at 9 or above.

**What to hunt down.** Texts overlapping during a hand-off; anything that moves linearly; labels in corners and frames; a title centered on a gradient; blurry scaled-up text; a dead moment; a hitch in the loop.

**A separate judge.** Have the critique done by a read-only subagent, separate from the one that built the film, set to reject by default; then ask a fresh agent to restate the message from the frames alone. If it can't, the film fails.

**Projects.** All.

## 13. Legibility checked at 360 px

**What.** Shrink the film to 360 px wide (the width of a handheld phone) and check that every piece of text reads.

**Why.** Most social views happen on a phone; text that is comfortable on a 27-inch screen becomes unreadable when the picture is reduced to about a fifth of its width (360 px for 1920 px).

**In HyperFrames.** The `telephone.png` command from § 12, run on the rendered MP4. If a word doesn't read on the sheet, increase the point size, cut the text or hold it longer. The author's rule: type big enough for a phone, every element readable for at least 1.5 s.

**Projects.** Web and social ads, music video (lyrics), show jingle streamed online. For TV, check instead on a reference monitor at viewing distance.

## 14. Detecting jumps and single-frame flashes in the final MP4

**What.** Measure the mean difference between each frame and the next, and flag (1) **jumps**: a difference more than 3 times larger than its neighbors' and greater than 2.0; (2) **single-frame flashes**: frame n differs from both neighbors while n−1 and n+1 look alike.

**Why.** A one-frame jump (an element appearing too early, a forgotten key, a botched edit) goes unnoticed in preview but shows up on air. Two big differences side by side mask each other in the first test: the second test catches them.

**In HyperFrames.** `python -I scripts/detecte_sauts.py rendu.mp4 --fps 30` (jump detector) after every delivery render. The script shrinks each frame to 180×180 grayscale and prints the suspicious frame numbers and timestamps; it writes nothing. Intentional cuts on the beat show up too: flag them as intentional, don't hide them. Memory: the script reads the film as a stream (one frame at a time); about 10 MB whatever the length (measured: 3 min at 60 fps). Before this version it needed about 750 MB per minute at 30 fps.

**Author's values.** Jump threshold: difference > 3 × max(neighbors, 0.3) and > 2.0 (out of 255). Flash threshold: min of the two differences > 2.0 and n−1/n+1 difference < 0.35 × that min. Delivery target: "0 unexplained jumps."

**Loops (not scripted here).** A loop must match in position (last frame ≈ frame 0) AND in velocity (motion entering frame 0 ≈ motion leaving it); also check the state at T, T − 1 frame and T − 1.75 frames; cycles must be whole numbers over the duration. Fix when the velocity breaks: add the spring tails from the 2 previous cycles.

**Projects.** All; essential for TV openers and looping jingles.

## 15. The "Example data" rule: nothing made up on screen

**What.** Every real data point is sourced on screen ("12 ChatGPT answers collected · Sept 25, 2026"); anything illustrative is labeled **"Example data"**, **"Example"** or **"Illustration"**. No product feature that doesn't exist.

**Why.** A figure on screen commits the advertiser; a made-up number destroys the film's credibility and can create legal exposure.

**In HyperFrames.** A `facts.md` file in the film's folder: every figure with its source and date. No `facts.md`, no figure on screen. The labels are variables in the FR/EN dictionary (§ 11).

**The author's related rules.**
- Publishing captions stay true: no "made in 10 minutes" if that's false, no "zero external tools" if sound libraries were used, no "in one shot" after several iterations.
- Real UI only: capture the actual interface; if it is out of reach, ask for screenshots or clearly label a recreated interface as illustrative.
- With a reference video: take its grammar (palette, typography, shot length, transitions, camera, texture), never its content or logos.
- Remake mode: credit the original brand, never co-brand in a way that suggests a partnership, no photos of people from the reference, never reuse its music or voice.

**Projects.** Ad and corporate film (mandatory), opener (exact credits).

## 16. Other quality rules kept

- **Determinism**: never `Math.random`, use a seeded generator (mulberry32); rendering the same second twice must produce the same frames. HyperFrames requires the same thing; `--docker` aims for a deterministic render from one machine to another (byte-for-byte identity of the encoded file is not guaranteed by the documentation read).
- **Before the master**: 4 stills (`npx hyperframes snapshot`) reviewed and fixed, then a draft (`--quality draft`) to judge the rhythm, not the sharpness, and only then the delivery render.
- **Against the "AI look"**: a single accent color; only one thing moves at a time; one shape system from start to finish, transformations rather than cuts; banned: rainbow gradients, particles, glowing chrome, emojis, lorem ipsum, gratuitous 3D flips. Always enforce the brand's font (the default font gives the machine away).
- **Director's brief before any code**: duration, master format, derived formats from the same timeline, subject and promise in one line, audience, channel, **one named reference style** (never "modern premium"), timed states, 6 key beats, list of layers, sound plan; then wait for sign-off.
- **Poster frame as frame 0** (some platforms ignore the thumbnail): `ffmpeg -i film.mp4 -i affiche.png -filter_complex "[0:v][1:v]overlay=0:0:enable='eq(n,0)'[v]" -map "[v]" -map 0:a? -c:a copy film_affiche.mp4`.
- **The author's final encode**: BT.709, TV range (`-color_range tv -colorspace bt709`), libx264 CRF 16, AAC 256k, `+faststart`. HyperFrames' `--quality looks` is already CRF 16; check the color metadata with `ffprobe`.
- **Dressing filmed footage**: full-frame cutaways of 3 to 10 s with at least 2 s of face in between, or transparent panels in the empty space; ask for the density first (about 33 s: medium = 3 shots, heavy = 4 to 5).
- **Quick diagnosis**: blurry text or washed-out logo → go back to code and a real SVG; stutter on export → a hidden clock or CSS transitions; a loop that jumps → velocity not matched; cheap, bouncy look → springs with damping ≥ 0.72; black WebGL → software rendering flags.

---

## What not to carry over

**Specific to macOS or the author's machine.**
- `open -R` and "Reveal in Finder"; the font `/System/Library/Fonts/Helvetica.ttc`; `--use-angle=metal`; `brew`; paths `~/Desktop/Howseen AI/...`, `~/.config/21st.key`, symlink `$CLAUDE_JOB_DIR/tmp/hv`; workarounds for his environment's sandbox (no heredoc, no `$(...)`); "Mac left on overnight."
- The macOS cursor and macOS window traffic lights of the "fictional Mac apps": Apple's trade dress, to be replaced with neutral drawings.
- His in-house engine (`render_template.py`, Playwright, local HTTP server, Chromium flags, rendering in 3 parallel chunks): HyperFrames replaces all of that with its CLI.

**Specific to the author and his brand.**
- Howseen palette and fonts, Howseen logo rules, the `launch20/`, `frame/`, `reel2/`, `h20/` folders, `INDEX.md` (not in the repository).
- The list of Mixkit tracks with their measured drops and the list of SFX IDs: specific to his films; if you use Mixkit, read the license yourself, especially for TV broadcast.
- A library of prompts attributed to named people, the "Playbook Opus 5.5," the "original | opus 5.5 copy" split-screen format, model effort levels.

**Risky practices, not to be carried over.**
- **Faces from thispersondoesnotexist.com** cropped to 76% "to make the watermark disappear": the site shows no terms of use (checked on October 11, 2026), so no right of reuse is established, and a generated face can resemble a real person with no way to check. Use neutral drawn avatars or people who have signed a release.
- **YouTube memes downloaded** with `yt_dlp` and settings that bypass the platform's protections: clips from copyrighted films and shows, YouTube's terms violated. Out of the question for a client.
- **Undocumented APIs and scraping**: `unsplash.com/napi`, Mixkit file URLs reconstructed by digging through the HTML, the Pexels CDN used because search blocks scripts. Go through the official APIs with a key, or download manually with a verified license.
- **A key sent to 21st.dev with a fake User-Agent** (`claude-code-mcp-client/1.0`) to get past Cloudflare protection: client impersonation and circumvention of a protection. Banned, like any sending of a key to an unvetted service.
- **1:1 remake mode of a third-party launch film**: even with the author's honesty rules, copying someone else's work shot by shot for another brand carries a risk of infringement and unfair free-riding. Keep only the grammar study (§ 15).
- **Scraping a site's visual identity with Firecrawl** and synthetic voices from third-party services: use them only with the client's agreement and knowing what leaves the machine.
